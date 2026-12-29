const fileInput=document.querySelector("#chart-file");
const preview=document.querySelector("#chart-preview");
const emptyState=document.querySelector("#empty-state");
const meta=document.querySelector("#image-meta");
const report=document.querySelector("#report");
const title=document.querySelector("#result-title");
const state=document.querySelector("#report-state");
let selectedFile=null;
let previewUrl=null;

function showMessage(message,heading="Notice"){
  title.textContent=heading;
  report.textContent=message;
  state.textContent="Updated";
}
fileInput.addEventListener("change",()=>{
  const file=fileInput.files?.[0];
  if(!file)return;
  if(file.size>8*1024*1024){showMessage("Choose an image smaller than 8 MB.","Image too large");fileInput.value="";return;}
  if(!["image/png","image/jpeg","image/webp","image/bmp"].includes(file.type)){showMessage("Choose a PNG, JPG, WEBP or BMP image.","Unsupported image");fileInput.value="";return;}
  selectedFile=file;
  if(previewUrl)URL.revokeObjectURL(previewUrl);
  previewUrl=URL.createObjectURL(file);
  preview.src=previewUrl;preview.hidden=false;emptyState.hidden=true;
  meta.textContent=file.name;
  showMessage("Image loaded. Record what you observe, then review it.","Chart ready");
});
document.querySelector("#remove-image").addEventListener("click",()=>{
  selectedFile=null;fileInput.value="";preview.removeAttribute("src");preview.hidden=true;emptyState.hidden=false;meta.textContent="No image selected";
  if(previewUrl)URL.revokeObjectURL(previewUrl);previewUrl=null;
  showMessage("Choose a historical or simulated chart image to begin.","No review yet");
});
document.querySelector("#review-button").addEventListener("click",async()=>{
  const values={trend:document.querySelector("#trend").value,shape:document.querySelector("#shape").value,level:document.querySelector("#level").value,reaction:document.querySelector("#reaction").value,candle:document.querySelector("#candle").value,volume:document.querySelector("#volume").value};
  state.textContent="Reviewing…";
  try{
    const response=await fetch("/api/review",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(values)});
    const result=await response.json();if(!response.ok)throw new Error(result.error||"Review failed.");
    title.textContent=result.label;
    report.textContent=result.explanation+"\n\nRECORDED OBSERVATIONS\n"+result.notes.map(item=>"— "+item).join("\n")+"\n\nThis is a descriptive review, not a forecast, trade instruction or probability of profit.";
    state.textContent="Review complete";
  }catch(error){showMessage(error.message,"Could not review");}
});
document.querySelector("#describe-button").addEventListener("click",async()=>{
  if(!selectedFile){showMessage("Choose a chart image first.","No image selected");return;}
  const key=document.querySelector("#api-key").value.trim();
  const model=document.querySelector("#model").value.trim();
  if(!key||!model){showMessage("Enter your API key and vision model first.","API details needed");return;}
  const button=document.querySelector("#describe-button");
  const body=new FormData();body.append("image",selectedFile);body.append("api_key",key);body.append("model",model);
  button.disabled=true;button.textContent="Requesting description…";state.textContent="Sending image to provider…";
  try{
    const response=await fetch("/api/describe",{method:"POST",body});
    const result=await response.json();if(!response.ok)throw new Error(result.error||"Description request failed.");
    title.textContent="AI IMAGE DESCRIPTION";report.textContent=result.description+"\n\nAI-generated descriptions can be inaccurate. Verify observations manually.";
    state.textContent="Description received";
  }catch(error){showMessage(error.message,"Vision request failed");}
  finally{button.disabled=false;button.textContent="Describe uploaded chart";document.querySelector("#api-key").value="";}
});
