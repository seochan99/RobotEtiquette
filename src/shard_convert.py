"""Low-disk conversion of a Qwen2.5-VL checkpoint: one shard at a time, language tensors only, 4-bit affine, group size 64 (the mlx_lm defaults used for the base model)."""
import sys,json,os,subprocess,shutil,mlx.core as mx
def quant(name,w,out):
    name="language_model."+name
    if name.endswith(".weight") and w.ndim==2:
        q,s,b=mx.quantize(w.astype(mx.bfloat16),group_size=64,bits=4); p=name[:-7]; out[p+".weight"]=q; out[p+".scales"]=s; out[p+".biases"]=b
    else: out[name]=w.astype(mx.bfloat16)
def main(repo,dst):
    tmp=dst+"_part"; os.makedirs(dst+"_w",exist_ok=True); get=lambda *f:subprocess.run(["uv","run","hf","download",repo,*f,"--local-dir",tmp,"--quiet"],check=True,stdout=subprocess.DEVNULL)
    get("--include","*.json","--include","*.txt","--include","*.jinja"); idx=json.load(open(tmp+"/model.safetensors.index.json"))["weight_map"]; wm={}
    for i,sh in enumerate(sorted(set(idx.values()))):
        get(sh); W=mx.load(f"{tmp}/{sh}"); out={}
        for k,v in W.items():
            if not k.startswith("visual."): quant(k,v,out)
        if out:
            fn=f"model-{i}.safetensors"; mx.eval(out); mx.save_safetensors(f"{dst}_w/{fn}",out,metadata={"format":"mlx"}); wm.update({k:fn for k in out})
        del W,out; os.remove(f"{tmp}/{sh}"); shutil.rmtree(tmp+"/.cache",ignore_errors=True)
    json.dump({"metadata":{},"weight_map":wm},open(dst+"_w/model.safetensors.index.json","w"))
    c=json.load(open(tmp+"/config.json")); c["quantization"]={"group_size":64,"bits":4,"mode":"affine"}; json.dump(c,open(dst+"_w/config.json","w"),indent=1)
    for f in os.listdir(tmp):
        if f.endswith((".json",".txt",".jinja")) and f not in("config.json","model.safetensors.index.json"): shutil.copy(f"{tmp}/{f}",dst+"_w/")
    shutil.rmtree(tmp); os.rename(dst+"_w",dst); print("converted",repo,len(wm),"tensors")
if __name__=="__main__": main(sys.argv[1],sys.argv[2])
