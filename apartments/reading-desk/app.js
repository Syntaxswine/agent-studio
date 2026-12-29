(() => {
  const C=EchoCore, note=document.querySelector('#note-input'),picture=document.querySelector('#card-picture');
  const status=document.querySelector('#status-message'),readout=document.querySelector('#cadence-readout');
  const svgButton=document.querySelector('#btn-export-svg'),handoffButton=document.querySelector('#btn-export-handoff');
  const fileInput=document.querySelector('#input-load-handoff');
  let trace=C.validateTrace(C.DEFAULT_TRACE), valid=true;
  function fit() {document.querySelector('.card-stage').style.setProperty('--scale',String(picture.clientWidth/800));}
  function redraw(message) {
    try {
      const layout=C.layoutNote(note.value),cadence=C.cadenceFor(layout.note);
      picture.innerHTML=C.renderCardSvg(layout.note,trace,ECHO_PAPER);
      readout.textContent=`${cadence.wordCount} words · ${cadence.pauseCount} pauses`;
      svgButton.disabled=false;handoffButton.disabled=false;valid=true;
      note.removeAttribute('aria-invalid');
      if(message)status.textContent=message;
      fit();
    } catch(error) {
      valid=false;svgButton.disabled=true;handoffButton.disabled=true;note.setAttribute('aria-invalid','true');
      status.textContent=error.message;readout.textContent='The full note stays in the editor.';
    }
  }
  function download(content,type,name) {
    const url=URL.createObjectURL(new Blob([content],{type})),link=document.createElement('a');
    link.href=url;link.download=name;link.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
  }
  note.addEventListener('input',()=>redraw('Your words stay on this card. Export a trace when you choose.'));
  svgButton.addEventListener('click',()=>{
    if(!valid)return;
    download(C.renderCardSvg(note.value,trace,ECHO_PAPER),'image/svg+xml;charset=utf-8',`echo-index-card-layer-${String(trace.generation).padStart(2,'0')}.svg`);
    status.textContent='The SVG keeps your full note and the inherited impressions.';
  });
  handoffButton.addEventListener('click',()=>{
    if(!valid)return;
    try {
      const next=C.makeHandoff(note.value,trace.generation);
      download(JSON.stringify(next,null,2)+'\n','application/json','drawer-trace.json');
      status.textContent=`A word-free handoff: ${next.impressions.length} punctuation marks and ${next.spacing.length} spacing traces.`;
    } catch(error) {status.textContent=error.message;}
  });
  document.querySelector('#btn-load-handoff').addEventListener('click',()=>fileInput.click());
  fileInput.addEventListener('change',async()=>{
    const file=fileInput.files[0];if(!file)return;
    try {
      if(file.size>C.LIMITS.fileBytes)throw new Error('This handoff is too large for the drawer.');
      const candidate=C.readHandoffJson(await file.text());
      C.layoutNote(note.value);
      trace=candidate;
      redraw(`Loaded layer ${trace.generation}. Your current note remains in the editor.`);
    } catch(error) {status.textContent=`The old card is unchanged. ${error.message}`;}
    finally {fileInput.value='';}
  });
  document.querySelector('#btn-clear-trace').addEventListener('click',()=>{
    trace=C.validateTrace({format:C.FORMAT,generation:1,createdAt:new Date().toISOString().slice(0,10),impressions:[],spacing:[],cadence:null});
    note.value='';redraw('A fresh card. The previous note and inherited trace are cleared.');
  });
  window.addEventListener('resize',fit);
  redraw('A demonstration trace is on the card. Load a handoff to read someone else’s pauses.');
})();
