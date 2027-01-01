"use client";
import { useState, useEffect, useRef } from "react";
import { Braces, ListChecks, ImagePlus, Mic, Volume2, Square, AudioLines } from "lucide-react";
import "./hud.css";

type Listener = {
  processLocally:boolean; lang:string; start():void; abort():void;
  onresult:(event:{results:{transcript:string}[][]})=>void;
  onend:()=>void; onerror:()=>void;
};
type Engine = {new():Listener; available?:(opts:{langs:string[],processLocally:boolean})=>Promise<string>};

export function Hud({busy,creating,online,count,answer,onDictate,onExample,quick}:{
  quick:boolean;onExample:(s:string)=>void;busy:boolean;creating:boolean;online:boolean;count:number;answer:string;onDictate:(s:string)=>void;
}) {
  const [clock,setClock]=useState("");
  const [speaking,speak]=useState(false);
  const [listening,listen]=useState(false);
  const [notice,setNotice]=useState("");
  const [checking,check]=useState(false);
  const microphone=useRef<Listener|null>(null);
  useEffect(()=>{
    const tick=()=>setClock(new Date().toLocaleTimeString("pt-BR"));
    const first=setTimeout(tick,0);
    const timer=setInterval(tick,1000);
    return ()=>{clearTimeout(first);clearInterval(timer);micStop();window.speechSynthesis?.cancel();};
    function micStop(){microphone.current?.abort();}
  },[]);
  async function dictate(){
    setNotice("");
    if(listening){microphone.current?.abort();listen(false);return;}
    check(true);
    const browser=window as Window & {SpeechRecognition?:Engine;webkitSpeechRecognition?:Engine};
    const Engine=browser.SpeechRecognition || browser.webkitSpeechRecognition;
    try {
      if(!Engine?.available) throw Error();
      const availability=await Promise.race([
        Engine.available({langs:["pt-BR"],processLocally:true}),
        new Promise<string>(resolve=>setTimeout(()=>resolve("timeout"),2500))
      ]);
      if(availability!=="available") throw Error();
      const mic=new Engine();
      if(!("processLocally" in mic)) throw Error();
      mic.lang="pt-BR";
      mic.processLocally=true;
      mic.onresult=e=>onDictate(e.results[0][0].transcript);
      mic.onend=()=>listen(false);
      mic.onerror=()=>{listen(false);setNotice("Confira a permissão do microfone.");};
      microphone.current=mic;
      mic.start();
      listen(true);
    } catch {setNotice("Ditado local em português indisponível neste navegador.");}
    finally {check(false);}
  }
  function read(){
    setNotice("");
    const synth=window.speechSynthesis;
    if(speaking){synth.cancel();speak(false);return;}
    const voice=synth?.getVoices().find(v=>v.localService && /^pt-BR$/i.test(v.lang));
    if(!voice){setNotice("Voz local pt-BR indisponível neste computador.");return;}
    const utterance=new SpeechSynthesisUtterance(answer.slice(0,2500));
    utterance.voice=voice;utterance.lang="pt-BR";
    utterance.onend=()=>speak(false);
    utterance.onerror=()=>{speak(false);setNotice("Não foi possível ler a resposta.");};
    speak(true);synth.speak(utterance);
  }
  const source=answer.replace(/^_(?:Nexus|Nivulora|Noryzi) · /,"_Norix · ");
  const origin=source.startsWith("_Qwen")?"Qwen local":source.includes("_Norix · análise estática")?"Análise local":source.startsWith("_Norix · português")?"Português neural":source.startsWith("_Norix · neural")?"Neural verificada":source.startsWith("_Norix · correção")?"Lógica local":source.startsWith("_Norix")?"Motor próprio":answer.startsWith("SD-Turbo")?"SD-Turbo":"";
  const state=!online?"Sem conexão":creating?"Renderizando":busy?"Processando":speaking?"Falando":listening?"Escutando":"Pronto";
  return <section className="nxpanel" data-active={busy||speaking} data-small={count>0}>
    <div className="nxside"><span>HORA LOCAL</span><strong>{clock||"––:––:––"}</strong>
      <span>Horário do dispositivo</span></div>
    <div className="nxcenter">
      <svg viewBox="-160 -160 320 320" aria-hidden="true">
        <defs>
          <radialGradient id="plasma"><stop stopColor="currentColor" stopOpacity=".06"/><stop offset=".68" stopColor="currentColor" stopOpacity=".02"/><stop offset="1" stopColor="currentColor" stopOpacity=".24"/></radialGradient>
        </defs>
        <g fill="none" stroke="currentColor">
          <circle r="151" strokeDasharray="1 4" strokeWidth="4" opacity=".55"/>
          <circle r="139" strokeWidth=".5" opacity=".4"/>
          <circle r="135" strokeWidth="4" strokeDasharray="105 10 36 61" className="nxrotate"/>
          <circle r="125" strokeDasharray="1 3" strokeWidth="7" opacity=".42"/>
          <circle r="112" strokeWidth="2" strokeDasharray="55 7 8 18" className="nxrotate nxreverse"/>
          <circle r="103" strokeWidth=".6" fill="url(#plasma)"/>
          <g className="nxrotate">{Array.from({length:22},(_,i)=><ellipse key={i} rx="95" ry="70" transform={"rotate("+i*8+")"} opacity=".18" strokeWidth=".9"/>)}</g>
          <circle r="66" strokeWidth=".5" opacity=".65"/>
          <g className="nxfield">
            {Array.from({length:25},(_,i)=>{
              const lat=(i-12)*Math.PI/26;
              return <ellipse key={i} cy={Math.sin(lat)*59} rx={Math.cos(lat)*61} ry={Math.cos(lat)*14} strokeWidth=".8" opacity=".58"/>;
            })}
          </g>
          <path d="M-17 19V-19L17 19V-19" strokeWidth="5" strokeLinecap="round" strokeLinejoin="round"/>
          {[0,90,180,270].map(a=><path key={a} transform={"rotate("+a+")"} d="M0 -157V-133 M-5 -147H5" strokeWidth="2"/>)}
        </g>
      </svg>
      <div role="status" className="nxstate">{!count && <strong>NORIX · </strong>}{state}</div>
    </div>
    <div className="nxside"><span>SESSÃO</span><strong>{count} mensagens</strong><span>{online?"Motor conectado":"Motor indisponível"}</span></div>
    {count>0 && origin && !busy && <span className="nxorigin">{origin}</span>}
    <div className="nxcontrols">
      <button disabled={busy||speaking||checking} onClick={dictate}>{listening?<Square/>:<Mic/>}{checking?"Verificando…":listening?"Parar":"Falar"}</button>
      <button disabled={busy||listening||checking||!answer} onClick={read}>{speaking?<AudioLines/>:<Volume2/>}{speaking?"Parar leitura":"Ouvir"}</button>
    </div>
    {quick && count===0 && <div className="nxquick">
      <button onClick={()=>onExample("Use [1, 2, 2, 4, 7], separe os pares, tire os repetidos, dobre e some")}><ListChecks/>Resolver por etapas</button>
      <button onClick={()=>onExample("Revise meu código Python\n~~~python\n\n~~~")}><Braces/>Revisar Python</button>
      <button onClick={()=>onExample("Crie uma imagem de ")}><ImagePlus/>Criar imagem</button>
    </div>}
    {notice && <p role="alert">{notice}<button aria-label="Fechar aviso" onClick={()=>setNotice("")}>×</button></p>}
  </section>;
}
