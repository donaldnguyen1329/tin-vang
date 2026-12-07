// Bộ dựng wallstreet – các cảnh riêng của bản tin vàng HuyK (tiếng Việt).
// Nạp sau lib/vpro.js. Dùng máy dựng của skill wallstreet-explainer (người dẫn, phụ đề, xuất video),
// nhưng chữ, số tự vẽ: số viết kiểu Việt (3.676,00), không tách từng ký tự, số chạy dừng đúng chuỗi phiếu.
(()=>{
const {S,W,hostBox,zoomer,avatar}=KIT_VERT;
const c01=x=>Math.max(0,Math.min(1,x)),f1=x=>(+x).toFixed(1),f3=x=>(+x).toFixed(3);
const oc=k=>1-Math.pow(1-c01(k),3);
const ap=(t,t0,d=.28)=>{const k=oc((t-t0)/d);return k<=0?null:`opacity:${f3(k)};transform:translateY(${f1((1-k)*26)}px)`;};
const esc=s=>String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;');
const CHAY=.9;   // số chạy trong 0,9 giây rồi đứng yên đúng chuỗi phiếu

// Số kiểu Việt: dấu chấm nghìn, dấu phẩy thập phân. Khi k>=1 trả NGUYÊN chuỗi phiếu.
function soChay(chuoi,ta,t){
 const m=/^([\d.]+)(?:,(\d+))?$/.exec(chuoi);if(!m)return chuoi;
 const k=c01((t-ta)/CHAY);if(k>=1)return chuoi;
 const dec=(m[2]??'').length,N=parseFloat(m[1].replace(/\./g,'')+(m[2]?'.'+m[2]:''));
 const v=N*oc(k);let [i,f]=v.toFixed(dec).split('.');i=i.replace(/\B(?=(\d{3})+(?!\d))/g,'.');
 return f?`${i},${f}`:i;
}
const tren=(p,t,c)=>p.tren?`<div class="v-topfade"></div>${p.trenGiua?`<div class="hk-ctr" style="top:140px;${ap(t,c.t0+.05)??'opacity:0'}"><span class="hk-pill">${esc(p.tren)}</span></div>`:`<div class="hk-pill" style="${ap(t,c.t0+.05)??'opacity:0'}">${esc(p.tren)}</div>`}`:'';
const duoi=(p,t,c)=>p.duoi?`<div class="hk-src" style="${ap(t,p.duoiAt??c.t0+.4)??'opacity:0'}">${esc(p.duoi)}</div>`:'';

// ---- người dẫn + 1 số lớn (mở bài, giá thế giới) ----
S('hk-so',{help:{tren:'nhãn trên',trenGiua:'nhãn giữa',duoi:'nguồn · giờ',duoiAt:'lúc hiện nguồn',so:'số lớn',nhan:'dòng chữ',dong:'dòng số phụ',zoom:'景别'},host:true,real:()=>true,minDur:2,says:'Người dẫn, trên đầu một số lớn chạy tới đúng giá trị',need:['so'],
 draw(p,c){const zf=zoomer(p,c);
  return t=>{const z=zf(t);let h=hostBox(t,z.s,z.x)+'<div class="v-botfade" style="opacity:.55"></div>'+tren(p,t,c);
   for(const l of p.nhan??[]){const st=ap(t,l._at);if(st)h+=`<div class="hk-lab" style="top:${l._y}px;font-size:${l._size??46}px;${st}">${esc(l._text)}</div>`;}
   const s=p.so,st=ap(t,s._at,.2);
   if(st)h+=`<div class="hk-big" style="top:${s._y??300}px;font-size:${s._size??240}px;${st}">${soChay(s._chuoi,s._at,t)}${s._donvi?`<u>${esc(s._donvi)}</u>`:''}</div>`;
   for(const l of p.dong??[]){const st2=ap(t,l._at);if(st2)h+=`<div class="hk-ctr" style="top:${l._y}px;${st2}"><span class="hk-sub2">${esc(l._truoc??'')}<b>${esc(l._so)}</b>${esc(l._sau??'')}</span></div>`;}
   return h+duoi(p,t,c);};}
});

// ---- bảng giá: nền xưởng mờ, người dẫn trong vòng tròn góc phải ----
S('hk-bang',{help:{tieu_de:'tiêu đề',don_vi:'đơn vị',dong:'các dòng',note:'ghi chú',fine:'nguồn',noteAt:'lúc hiện',nen:'ảnh nền'},host:true,real:()=>true,minDur:3,says:'Bảng giá các hãng, từng dòng hiện khi được nhắc',need:['dong'],
 draw(p,c){const rows=p.dong,n=rows.length,top=380,rh=Math.min(180,(1110-top)/n-14);
  return t=>{let h=`<div class="hk-bg" style="background-image:url(${p.nen})"></div><div class="hk-tint"></div>`;
   h+=`<div class="hk-h" style="${ap(t,c.t0)??'opacity:0'}">${esc(p.tieu_de)}</div><div class="hk-unit" style="${ap(t,c.t0+.1)??'opacity:0'}">${esc(p.don_vi)}</div>`;
   const sh=ap(t,c.t0+.2);if(sh)h+=`<div class="hk-th" style="left:${510}px;${sh}">MUA VÀO</div><div class="hk-th" style="left:${770}px;${sh}">BÁN RA</div>`;
   rows.forEach((r,i)=>{const st=ap(t,r._at,.3);if(!st)return;
    h+=`<div class="hk-row${r._hl?' hl':''}" style="top:${f1(top+i*(rh+14))}px;height:${f1(rh)}px;${st}"><div class="nm">${esc(r._ten)}</div><div class="tm">${esc(r._gio)}</div><div class="v" style="left:466px">${esc(r._mua)}</div><div class="v br" style="left:726px">${esc(r._ban)}</div></div>`;});
   const yn=top+n*(rh+14)+6;
   const sn=ap(t,p.noteAt??c.t0+.6);if(sn&&p.note)h+=`<div class="hk-note" style="top:${f1(yn)}px;${sn}">${esc(p.note)}</div>`;
   if(sn&&p.fine)h+=`<div class="hk-fine" style="top:${f1(yn+50)}px;${sn}">${esc(p.fine)}</div>`;
   return h+avatar(t,930,178,190);};}
});

// ---- câu hỏi + 2 thẻ số ----
S('hk-hoi',{help:{hoi:'câu hỏi',hoiAt:'lúc hiện',the:'thẻ số',theY:'vị trí thẻ',duoi:'nguồn',duoiAt:'lúc',zoom:'景别'},host:true,real:()=>true,minDur:2,says:'Câu hỏi trên đầu, rồi hai thẻ số trả lời',need:['hoi'],
 draw(p,c){const zf=zoomer(p,c);
  return t=>{const z=zf(t);let h=hostBox(t,z.s,z.x)+'<div class="v-topfade" style="height:760px"></div>';
   const sq=ap(t,p.hoiAt??c.t0+.05);if(sq)h+=`<div class="hk-q" style="${sq}"><i>?</i>${esc(p.hoi)}</div>`;
   (p.the??[]).forEach((x,i)=>{const st=ap(t,x._at,.25);if(!st)return;
    h+=`<div class="hk-card${x._hl?' hl':''}" style="left:${i?560:50}px;top:${p.theY??420}px;${st}"><div class="t">${esc(x._nhan)}</div><div class="n">${x._chay?soChay(x._so,x._at,t):esc(x._so)}</div><div class="u">${esc(x._don_vi)}</div></div>`;});
   return h+duoi(p,t,c);};}
});

// ---- người dẫn + nhãn (góc nhìn, kết) ----
S('hk-host',{help:{tren:'nhãn',trenGiua:'nhãn giữa',duoi:'dòng dưới',duoiAt:'lúc',zoom:'景别'},host:true,real:()=>true,minDur:1,says:'Người dẫn nói, nhãn trên đầu',
 draw(p,c){const zf=zoomer(p,c);
  return t=>{const z=zf(t);return hostBox(t,z.s,z.x)+tren(p,t,c)+duoi(p,t,c);};}
});
})();
