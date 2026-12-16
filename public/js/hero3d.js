(function(){
  var box=document.querySelector('.hx2-orb'); if(!box) return;
  var cv=document.createElement('canvas'); box.insertBefore(cv,box.firstChild);
  var ctx=cv.getContext('2d'); var chips=[].slice.call(box.querySelectorAll('.orb-c'));
  var reduce=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
  // икосаэдр, одно подразделение (80 граней), фиксированный "огранённый" разброс
  var p=(1+Math.sqrt(5))/2, V=[[-1,p,0],[1,p,0],[-1,-p,0],[1,-p,0],[0,-1,p],[0,1,p],[0,-1,-p],[0,1,-p],[p,0,-1],[p,0,1],[-p,0,-1],[-p,0,1]];
  var F=[[0,11,5],[0,5,1],[0,1,7],[0,7,10],[0,10,11],[1,5,9],[5,11,4],[11,10,2],[10,7,6],[7,1,8],[3,9,4],[3,4,2],[3,2,6],[3,6,8],[3,8,9],[4,9,5],[2,4,11],[6,2,10],[8,6,7],[9,8,1]];
  function nz(v){var l=Math.hypot(v[0],v[1],v[2]);return [v[0]/l,v[1]/l,v[2]/l]}
  V=V.map(nz); var cache={};
  function mid(a,b){var k=a<b?a+'_'+b:b+'_'+a; if(cache[k]===undefined){var m=nz([(V[a][0]+V[b][0])/2,(V[a][1]+V[b][1])/2,(V[a][2]+V[b][2])/2]);V.push(m);cache[k]=V.length-1}return cache[k]}
  var F2=[]; F.forEach(function(f){var a=f[0],b=f[1],c=f[2],ab=mid(a,b),bc=mid(b,c),ca=mid(c,a);F2.push([a,ab,ca],[b,bc,ab],[c,ca,bc],[ab,bc,ca])}); F=F2;
  var seed=7; function rnd(){seed=(seed*16807)%2147483647;return (seed-1)/2147483646}
  V=V.map(function(v){var r=1+(rnd()-.5)*.2;return [v[0]*r,v[1]*r*1.12,v[2]*r]});
  var L=nz([-.55,.75,.65]);
  var tones=['#161C23','#1B232C','#222B36','#2B3644','#364354','#445468'];
  var W=0,H=0,dpr=1;
  function size(){var r=box.getBoundingClientRect();W=r.width;H=r.height;dpr=Math.min(2,window.devicePixelRatio||1);cv.width=W*dpr;cv.height=H*dpr;cv.style.width=W+'px';cv.style.height=H+'px';ctx.setTransform(dpr,0,0,dpr,0,0)}
  size(); window.addEventListener('resize',size);
  var mx=0,my=0; box.addEventListener('pointermove',function(e){var r=box.getBoundingClientRect();mx=(e.clientX-r.left)/r.width-.5;my=(e.clientY-r.top)/r.height-.5});
  function rotY(v,a){return [v[0]*Math.cos(a)+v[2]*Math.sin(a),v[1],-v[0]*Math.sin(a)+v[2]*Math.cos(a)]}
  function rotX(v,a){return [v[0],v[1]*Math.cos(a)-v[2]*Math.sin(a),v[1]*Math.sin(a)+v[2]*Math.cos(a)]}
  var TILT=-0.32; // наклон орбит
  function ring(rx,ry,alpha){ctx.save();ctx.translate(W/2,H/2);ctx.rotate(TILT);ctx.beginPath();ctx.ellipse(0,0,rx,ry,0,0,Math.PI*2);ctx.strokeStyle='rgba(120,135,150,'+alpha+')';ctx.lineWidth=1;ctx.stroke();ctx.restore()}
  var t0=performance.now();
  function frame(now){
    var t=reduce?0:(now-t0)/1000;
    ctx.clearRect(0,0,W,H);
    var S=Math.min(W,H), R=S*.3;
    ring(S*.46,S*.15,.35); ring(S*.40,S*.25,.18);
    // кристалл
    var ay=t*.45+mx*.6, ax=.38+my*.35;
    var P=V.map(function(v){return rotX(rotY(v,ay),ax)});
    var faces=[];
    F.forEach(function(f){
      var a=P[f[0]],b=P[f[1]],c=P[f[2]];
      var u=[b[0]-a[0],b[1]-a[1],b[2]-a[2]],w=[c[0]-a[0],c[1]-a[1],c[2]-a[2]];
      var n=nz([u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]]);
      var cz=(a[2]+b[2]+c[2])/3,cx_=(a[0]+b[0]+c[0])/3,cy_=(a[1]+b[1]+c[1])/3;
      if(n[0]*cx_+n[1]*cy_+n[2]*cz<0){n=[-n[0],-n[1],-n[2]]}
      if(n[2]<=0) return;
      var d=Math.max(0,n[0]*L[0]+n[1]*L[1]+n[2]*L[2]);
      faces.push({f:f,d:d,z:cz})
    });
    faces.sort(function(a,b){return a.z-b.z});
    faces.forEach(function(o){
      var col; if(o.d>.93) col='#03D9FB'; else if(o.d>.86) col='#02A9C4'; else col=tones[Math.min(5,Math.floor(o.d*6.3))];
      ctx.beginPath();
      o.f.forEach(function(i,k){var x=W/2+P[i][0]*R,y=H/2-P[i][1]*R;k?ctx.lineTo(x,y):ctx.moveTo(x,y)});
      ctx.closePath();ctx.fillStyle=col;ctx.fill();ctx.strokeStyle='#080B0F';ctx.lineWidth=1.3;ctx.lineJoin='round';ctx.stroke()
    });
    // метки по орбите
    var rx=S*.46,ry=S*.15,cs=Math.cos(TILT),sn=Math.sin(TILT);
    chips.forEach(function(el,i){
      var a=t*.28+i*(Math.PI*2/chips.length);
      var ex=rx*Math.cos(a),ey=ry*Math.sin(a),z=Math.sin(a);
      var x=W/2+ex*cs-ey*sn,y=H/2+ex*sn+ey*cs;
      var sc=.86+.16*z;
      el.style.transform='translate(-50%,-50%) translate('+x.toFixed(1)+'px,'+y.toFixed(1)+'px) scale('+sc.toFixed(3)+')';
      el.style.opacity=(.62+.38*(z+1)/2).toFixed(2);
      el.style.zIndex=z>0?3:1;
    });
    if(!reduce) requestAnimationFrame(frame)
  }
  requestAnimationFrame(frame);
})();
