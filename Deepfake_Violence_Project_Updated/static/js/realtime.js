const video = document.getElementById('video');
const startBtn = document.getElementById('start');
const stopBtn = document.getElementById('stop');
const status = document.getElementById('status');
const facesDiv = document.getElementById('faces');
let stream=null, intervalId=null;
async function startCamera(){
  try{
    stream = await navigator.mediaDevices.getUserMedia({ video: true, audio: false });
    video.srcObject = stream;
  }catch(e){
    alert('Could not access camera: ' + e);
  }
}
function stopCamera(){
  if(stream){ stream.getTracks().forEach(t=>t.stop()); stream=null; video.srcObject=null; }
  if(intervalId) clearInterval(intervalId);
}
function captureFrameAndSend(){
  const canvas = document.createElement('canvas');
  canvas.width = video.videoWidth || 480;
  canvas.height = video.videoHeight || 360;
  const ctx = canvas.getContext('2d');
  ctx.drawImage(video, 0,0, canvas.width, canvas.height);
  const data = canvas.toDataURL('image/jpeg', 0.7);
  fetch('/realtime_stream', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ image: data })
  }).then(r=>r.json()).then(json=>{
    status.innerText = `Label: ${json.label} | Score: ${json.violence_score} | Level: ${json.violence_level}`;
    facesDiv.innerHTML = '';
    if(json.faces && json.faces.length){
      json.faces.forEach(f=>{
        const col = document.createElement('div'); col.className='col-6 mb-2';
        const card = document.createElement('div'); card.className='card';
        const img = document.createElement('img'); img.src='/' + f; img.className='card-img-top';
        card.appendChild(img); col.appendChild(card); facesDiv.appendChild(col);
      });
    }
  }).catch(e=>{ status.innerText = 'Error: '+e; });
}
startBtn.addEventListener('click', async ()=>{
  await startCamera();
  if(!stream) return;
  intervalId = setInterval(captureFrameAndSend, 1500); // every 1.5s
});
stopBtn.addEventListener('click', ()=>{ stopCamera(); status.innerText='Stopped'; facesDiv.innerHTML=''; });
