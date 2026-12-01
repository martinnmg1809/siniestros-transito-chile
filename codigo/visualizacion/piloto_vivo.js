/* Motor del piloto en navegador. Mismas categorías, cortes y coeficientes que Python. */
const FaroLive = (() => {
  const HORA = 3600000, ZONA = 'America/Santiago';
  const formato = new Intl.DateTimeFormat('en-CA', {timeZone: ZONA, year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',hourCycle:'h23'});
  function local(ms) {
    const p=Object.fromEntries(formato.formatToParts(new Date(ms)).map(x=>[x.type,x.value]));
    const fecha=`${p.year}-${p.month}-${p.day}`;
    return {fecha,hora:Number(p.hour),anio:Number(p.year),mes:Number(p.month)-1,
      semana:(new Date(fecha+'T12:00:00Z').getUTCDay()+6)%7};
  }
  function sumarDia(fecha,n) { return new Date(Date.parse(fecha+'T12:00:00Z')+n*24*HORA).toISOString().slice(0,10); }
  function ventana(fecha,hora,ahora) {
    const siguiente=Math.floor(ahora/HORA)*HORA+HORA;
    if(hora==='ahora') {
      if(fecha!==local(ahora).fecha) throw Error('Vuelve a Hoy o elige una hora para ese día.');
      return Array.from({length:12},(_,i)=>siguiente+i*HORA);
    }
    const base=Date.parse(fecha+'T00:00:00Z');
    const candidatos=Array.from({length:49},(_,i)=>base+(i-12)*HORA).filter(t=>{
      const p=local(t);return p.fecha===fecha && p.hora===Number(hora);
    });
    if(candidatos.length!==1) throw Error('Hora inexistente o repetida por cambio de horario. Usa Próximas 12 horas.');
    if(candidatos[0]<siguiente) throw Error('Elige una hora futura. El caso histórico permite explorar una fecha pasada.');
    return Array.from({length:12},(_,i)=>candidatos[0]+i*HORA);
  }
  function validarCaptura(c,ahora,maxMin) {
    if(!c||!Array.isArray(c.registros)||!c.registros.length) throw Error('Todavía no hay un pronóstico descargado.');
    for(const r of c.registros) {
      const ini=Date.parse(r.inicio),fin=Date.parse(r.fin);
      if(!Number.isFinite(ini)||!Number.isFinite(fin)||ini>fin||fin>ahora||ahora-ini>maxMin*60000)
        throw Error('El pronóstico guardado está vencido. Actualiza la conexión antes de calcular.');
    }
  }
  function posiciones(cfg,captura,tiempos) {
    const fechas=[...new Set(tiempos.map(t=>local(t).fecha))];
    const feriados=[];
    for(const r of captura.registros.filter(r=>r.tipo==='feriados')) {
      if(!Array.isArray(r.datos)||!r.datos.length) throw Error('Calendario de feriados incompleto.');
      for(const f of r.datos) {
        if(f.countryCode!=='CL'||!/^\d{4}-\d{2}-\d{2}$/.test(f.date)||Number(f.date.slice(0,4))!==r.anio)
          throw Error('Calendario de feriados inválido.');
        feriados.push(f.date);
      }
    }
    for(const f of fechas) {
      if(!captura.registros.some(r=>r.tipo==='feriados'&&r.anio===Number(f.slice(0,4)))) throw Error('Falta el calendario de ese año.');
      if(cfg.calendario[f]!=='no') throw Error('Fecha fuera del calendario revisado. El equipo debe validar su cobertura.');
      if(feriados.some(d=>Math.abs(Date.parse(f)-Date.parse(d))<=cfg.config.margen_dias_feriado*24*HORA))
        throw Error('Fecha cercana a un feriado: este período aún no está validado para el piloto.');
    }
    return tiempos.map(()=>0); // POS_FERIADO.index('no'), único período admitido.
  }
  function lluvias(cfg,captura,tiempos) {
    const matrices=[],celdas=[];
    for(const r of captura.registros.filter(r=>r.tipo==='clima')) {
      const respuestas=Array.isArray(r.datos)?r.datos:[r.datos];
      if(respuestas.length!==r.celdas.length) throw Error('Faltan celdas meteorológicas.');
      respuestas.forEach((d,i)=>{
        const c=r.celdas[i],h=d.hourly;
        if(d.error||d.utc_offset_seconds!==0||d.hourly_units?.precipitation!=='mm'||d.hourly_units?.time!=='unixtime'
          ||!Number.isFinite(d.latitude)||!Number.isFinite(d.longitude)||Math.max(Math.abs(d.latitude-c[0]),Math.abs(d.longitude-c[1]))>.26
          ||!h||!Array.isArray(h.time)||!Array.isArray(h.precipitation)||h.time.length!==h.precipitation.length)
          throw Error('Respuesta meteorológica inválida o de otra celda.');
        if(h.time.some((v,j)=>!Number.isFinite(v)||(j&&v-h.time[j-1]!==3600))) throw Error('Serie meteorológica incompleta o duplicada.');
        const ix=new Map(h.time.map((t,j)=>[t*1000,j]));
        matrices.push(tiempos.map(t=>{
          if(!ix.has(t)) throw Error('El pronóstico no cubre las 12 horas seleccionadas.');
          const v=h.precipitation[ix.get(t)];
          if(typeof v!=='number'||!Number.isFinite(v)||v<0) throw Error('Falta lluvia en una celda; no se asumirá tiempo seco.');
          return v;
        }));celdas.push(c);
      });
    }
    if(JSON.stringify(celdas)!==JSON.stringify(cfg.celdas)) throw Error('Cobertura meteorológica distinta de la referencia.');
    return matrices;
  }
  function tasa(m,f) {
    let eta=m.intercepto;
    for(let j=0;j<6;j++) {
      const k=m.categorias[j].indexOf(f[j]);
      if(k<0) throw Error('Categoría fuera del modelo entrenado.');
      eta+=m.coef_categorias[j][k];
    }
    eta+=(f[6]-m.tendencia_media)/m.tendencia_escala*m.coef_tendencia;
    const mu=Math.max(Math.exp(eta),1e-12);
    if(!Number.isFinite(mu)) throw Error('Estimación fuera del dominio numérico.');
    return mu;
  }
  function calcular(cfg,captura,fecha,hora,ahora) {
    validarCaptura(captura,ahora,cfg.config.antiguedad_max_captura_minutos);
    const ts=ventana(fecha,hora,ahora),pos=posiciones(cfg,captura,ts),p=lluvias(cfg,captura,ts);
    const horas=ts.map(t=>({inicio_local:new Date(t).toISOString(),esperados_poisson:0,esperados_m1:0,observados:null,lluvia_media:0}));
    const tramos=cfg.referencia.map((r,i)=>{
      const rain=p[r.celda];let total=0;
      rain.forEach((v,j)=>{
        const t=local(ts[j]),categoria=cfg.config.cortes_precipitacion_mm.filter(c=>v>=c).length;
        const mu=tasa(cfg.modelo,[i,t.hora,t.semana,t.mes,pos[j],categoria,t.anio-cfg.config.ajuste_desde]);
        total+=mu;horas[j].esperados_poisson+=mu;horas[j].esperados_m1+=r.tasa_m1;
        horas[j].lluvia_media+=v/cfg.referencia.length;
      });
      return {tramo:r.tramo,lat:r.lat,lon:r.lon,esperados_poisson:total,esperados_m1:r.tasa_m1*12,observados:null,lluvia_mm:rain.reduce((a,b)=>a+b,0)};
    });
    return {tipo:'vivo',nombre:'Pronóstico actualizado',inicio:new Date(ts[0]).toISOString(),fin:new Date(ts[11]+HORA).toISOString(),
      emision:new Date(ahora).toISOString(),ajuste:'2020–2024',clima:cfg.meteorologia_nombre+' · Open-Meteo',
      fuente:'Estimación experimental con lluvia pronosticada; no son siniestros confirmados.',tramos,horas,
      captura:captura.completa,modelo_sha256:cfg.modelo_sha256};
  }
  async function descargar(cfg,fetcher,ahora=()=>Date.now()) {
    const registros=[];
    async function pedir(url,extra) {
      const inicio=new Date(ahora()).toISOString(),ctrl=new AbortController(),timer=setTimeout(()=>ctrl.abort(),25000);
      try {
        const response=await fetcher(url,{signal:ctrl.signal});
        if(!response.ok) throw Error('Proveedor no disponible ('+response.status+').');
        const datos=await response.json();if(datos?.error) throw Error('El proveedor rechazó la consulta.');
        registros.push({...extra,url,inicio,fin:new Date(ahora()).toISOString(),datos});
      } finally {clearTimeout(timer);}
    }
    // Lotes secuenciales; orden fijo para alinear celdas y tramos.
    for(let i=0;i<cfg.celdas.length;i+=10) {
      const c=cfg.celdas.slice(i,i+10),q=new URLSearchParams({latitude:c.map(p=>p[0]).join(','),longitude:c.map(p=>p[1]).join(','),
        hourly:'precipitation',timezone:'GMT',models:cfg.config.meteorologia,forecast_days:'7',timeformat:'unixtime'});
      await pedir('https://api.open-meteo.com/v1/forecast?'+q,{tipo:'clima',celdas:c});
    }
    const inicio=local(ahora()).fecha,fin=sumarDia(inicio,7);
    for(const anio of new Set([Number(inicio.slice(0,4)),Number(fin.slice(0,4))]))
      await pedir('https://date.nager.at/api/v3/PublicHolidays/'+anio+'/CL',{tipo:'feriados',anio});
    return {completa:new Date(ahora()).toISOString(),modelo_sha256:cfg.modelo_sha256,registros};
  }
  return {local,sumarDia,ventana,validarCaptura,posiciones,lluvias,tasa,calcular,descargar};
})();
