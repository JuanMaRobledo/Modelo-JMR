// Informe A4 horizontal. Las cifras y las señales ya están calculadas en la tabla.
window.informeScreener = async function(rows, info) {
  const doc = new window.jspdf.jsPDF({orientation:"landscape", unit:"pt", format:"a4", compress:true, putOnlyUsedFonts:true});
  doc.setProperties({title:"Modelo JMR · "+info.title, author:"Modelo JMR"});
  const navy="#112844", teal="#006D65", gray="#52667B", mint="#73EDCE", white="#FFFFFF";
  const fmt = new Intl.NumberFormat("es-ES",{maximumFractionDigits:2,minimumFractionDigits:2});
  const number = (x,suffix="")=>Number.isFinite(x)?fmt.format(x)+suffix:"—";
  const pct = x=>Number.isFinite(x)?number(x*100,"%"):"—";
  const box=(x,y,w,h,color,r=0)=>{
    doc.setFillColor(color);
    if(r) doc.roundedRect(x,y,w,h,r,r,"F"); else doc.rect(x,y,w,h,"F");
  };
  function label(value,x,y,size,color=navy,bold=false,align="left",width=780){
    let str = String(value??"—").replace(/[\r\n\t]/g," ");
    doc.setFont("helvetica",bold?"bold":"normal").setFontSize(size).setTextColor(color);
    // Mantener los nombres con caracteres que Helvetica no puede representar.
    if(/[^\x20-\xff€‘’“”–—…]/.test(str)){
      const canvas=document.createElement("canvas");
      canvas.width=Math.ceil(width*3); canvas.height=Math.ceil(size*4.5);
      const ctx=canvas.getContext("2d");
      ctx.font=(bold?"bold ":"")+size*3+"px sans-serif"; ctx.fillStyle=color;
      ctx.fillText(str,0,size*3);
      doc.addImage(canvas,"PNG",x,y-size,width,size*1.5);
      return;
    }
    if(doc.getTextWidth(str)>width){
      str=str.slice(0,Math.ceil(width/size*5));
      while(str && doc.getTextWidth(str+"…")>width) str=str.slice(0,-1);
      str+="…";
    }
    doc.text(str,x,y,{align});
  }
  const perPage=12, pages=Math.ceil(rows.length/perPage);
  const total=key=>rows.filter(r=>r.signal[key]).length;
  const counts=[["SÍMBOLOS",rows.length],["VALUE",total("value")],["GARP",total("garp")],["AMBAS",total("both")]];
  for(let page=0;page<pages;page++){
    if(page) doc.addPage();
    box(0,0,842,91,navy);
    [7,12,17].forEach((h,i)=>box(31+i*6,31-h,4,h,mint,1));
    label("MODELO JMR    /    RENTA VARIABLE",58,29,9,mint,true);
    label(info.title,30,66,24,white,true,"left",406);
    counts.forEach(([key,value],i)=>{
      const x=457+i*92;
      box(x-12,27,.7,38,"#39516A");
      label(key,x,36,8,"#B9CDDF",true);
      label(value,x,62,20,i===3?mint:white,true);
    });
    label(info.filters,31,109,9,navy,true,"left",775);
    label(info.order,31,124,8.5,gray,false,"left",777);
    box(29,135,784,24,"#E5EEF3",5);
    label("SÍMBOLO",37,151,8,gray,true);
    label("EMPRESA  /  MERCADO",110,151,8,gray,true);
    label("ESTRATEGIA",302,151,8,gray,true);
    const right=[448,511,570,641,714,803];
    ["PRECIO","PER","PEG HIST.","FCF YIELD","ROIC 5A","DEUDA / EBITDA"].forEach((t,i)=>label(t,right[i],151,8,gray,true,"right"));
    rows.slice(page*perPage,(page+1)*perPage).forEach((r,i)=>{
      const y=160+i*30, v=r.valuation||{}, m=r.metrics||{};
      if(i%2) box(29,y,784,30,"#F3F7FA");
      label(r.ticker,37,y+18,9.5,navy,true,"left",69);
      label(r.name||r.ticker,110,y+13,9,navy,true,"left",181);
      label(r.exchange||r.region||"EE. UU.",110,y+24,7.5,gray,false,"left",181);
      const strategy=r.signal.label;
      const [bg,ink]=({Value:["#D8F5EF",teal],GARP:["#E6EAFF","#404BB0"],Ambas:[teal,white]})[strategy]||["#E9EEF3",gray];
      box(302,y+6,57,18,bg,5);
      label(strategy==="—"?(r.tier==="Pendiente"?"Pendiente":"—"):strategy,330.5,y+18,8,ink,true,"center",54);
      label(number(v.price),448,y+13,9,navy,true,"right",80);
      if(v.price) label((r.currency||"USD")+" · "+(v.live?"Yahoo":v.price_as_of||"Archivo"),448,y+24,7,gray,false,"right",80);
      [number(v.pe),number(v.peg),pct(v.fcf_yield),pct(m.roic_median_5y),number(m.net_debt_to_ebitda,"x")].forEach((n,k)=>
        label(n,right[k+1],y+18,9,k===2?teal:navy,k===2,"right",right[k+1]-right[k]-5));
    });
    box(30,528,782,1,"#D7E3EA");
    label("Archivo "+info.generated+"   /   "+info.live,31,544,8,gray,false,"left",775);
    label("Ambas se incluye en Value y GARP. ROIC mediano a 5 años. Deuda neta sobre EBITDA. Los datos ausentes se muestran con una raya.",31,558,8,gray);
    label("JMR    /    "+info.date+"    ·    "+info.range+"    ·    Selección informativa. No constituye una recomendación de inversión.",31,580,8,teal,true,"left",694);
    label((page+1)+"   /   "+pages,810,580,9,navy,true,"right");
    if(page%5===0) await new Promise(resolve=>setTimeout(resolve,0));
  }
  return doc.output("blob");
};
