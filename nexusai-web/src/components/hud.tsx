"use client";
import { useState, useEffect, useRef } from "react";
import { Mic, Volume2, Square, AudioLines } from "lucide-react";
import "./hud.css";

type Listener = {
  processLocally:boolean; lang:string; start():void; abort():void;
  onresult:(event:{results:{transcript:string}[][]})=>void;
  onend:()=>void; onerror:()=>void;
};
type Engine = {new():Listener; available?:(opts:{langs:string[],processLocally:boolean})=>Promise<string>};

export function Hud({busy,creating,online,count,answer,onDictate}:{
  busy:boolean;creating:boolean;online:boolean;count:number;answer:string;onDictate:(s:string)=>void;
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
  const state=!online?"Sem conexão":creating?"Renderizando":busy?"Processando":speaking?"Falando":listening?"Escutando":"Pronto";
  return <section className="nxpanel" data-active={busy||speaking} data-small={count>0}>
    <div className="nxside"><span>HORA LOCAL</span><strong>{clock||"––:––:––"}</strong>
      <div className="nxsignal">{Array.from({length:32},(_,i)=><i key={i} style={{height:(4+14*Math.abs(Math.sin(i*2.7)*Math.cos(i*.28)))+"px"}}/>)}</div></div>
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
          <path d="M-27 20V-20L0 8V-20L27 8V-20M0 8V20M27 8V20" strokeWidth="5" strokeLinejoin="round"/>
        </g>
      </svg>
      <div role="status" className="nxstate">{state}</div>
    </div>
    <div className="nxside"><span>SESSÃO</span><strong>{count} mensagens</strong><span>{online?"Motor conectado":"Motor indisponível"}</span></div>
    <div className="nxcontrols">
      <button disabled={busy||speaking||checking} onClick={dictate}>{listening?<Square/>:<Mic/>}{checking?"Verificando…":listening?"Parar":"Falar"}</button>
      <button disabled={busy||listening||checking||!answer} onClick={read}>{speaking?<AudioLines/>:<Volume2/>}{speaking?"Parar leitura":"Ouvir"}</button>
    </div>
    {notice && <p role="alert">{notice}<button aria-label="Fechar aviso" onClick={()=>setNotice("")}>×</button></p>}
  </section>;
}
