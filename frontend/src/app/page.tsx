"use client";

import { useEffect, useRef, useState } from "react";

export default function Home() {
  const videoRef = useRef<HTMLVideoElement>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [ws, setWs] = useState<WebSocket | null>(null);
  const [gesture, setGesture] = useState<string>("WAITING...");
  const [isConnected, setIsConnected] = useState<boolean>(false);

  useEffect(() => {
    // 1. Setup WebSocket connection
    const socket = new WebSocket("ws://localhost:8000/ws/stream");
    
    socket.onopen = () => {
      console.log("WebSocket Connected");
      setIsConnected(true);
    };

    socket.onmessage = (event) => {
      const data = JSON.parse(event.data);
      setGesture(data.gesture || "None");
      
      // Draw landmarks
      const canvas = canvasRef.current;
      const ctx = canvas?.getContext("2d");
      if (canvas && ctx && data.landmarks) {
        ctx.clearRect(0, 0, canvas.width, canvas.height);
        ctx.fillStyle = "#00ff00";
        for (const lm of data.landmarks) {
          ctx.beginPath();
          ctx.arc(lm.x * canvas.width, lm.y * canvas.height, 5, 0, 2 * Math.PI);
          ctx.fill();
        }
      }
    };

    socket.onclose = () => {
      console.log("WebSocket Disconnected");
      setIsConnected(false);
    };

    setWs(socket);

    // 2. Setup Webcam
    let stream: MediaStream | null = null;
    let frameInterval: NodeJS.Timeout;

    const startWebcam = async () => {
      try {
        stream = await navigator.mediaDevices.getUserMedia({ video: true });
        if (videoRef.current) {
          videoRef.current.srcObject = stream;
        }

        // 3. Capture frames and send via WebSocket
        frameInterval = setInterval(() => {
          if (videoRef.current && socket.readyState === WebSocket.OPEN) {
            const tempCanvas = document.createElement("canvas");
            tempCanvas.width = 640;
            tempCanvas.height = 480;
            const tempCtx = tempCanvas.getContext("2d");
            if (tempCtx) {
              tempCtx.drawImage(videoRef.current, 0, 0, tempCanvas.width, tempCanvas.height);
              const dataUrl = tempCanvas.toDataURL("image/jpeg", 0.7);
              socket.send(dataUrl);
            }
          }
        }, 100); // 10 fps
      } catch (err) {
        console.error("Error accessing webcam", err);
      }
    };

    startWebcam();

    // Cleanup
    return () => {
      if (stream) stream.getTracks().forEach(track => track.stop());
      clearInterval(frameInterval);
      if (socket) socket.close();
    };
  }, []);

  return (
    <div className="min-h-screen bg-slate-950 text-slate-200 font-sans p-6 md:p-12 flex flex-col items-center">
      <header className="mb-10 text-center">
        <h1 className="text-4xl md:text-6xl font-black tracking-tight bg-clip-text text-transparent bg-gradient-to-r from-blue-400 to-emerald-400 mb-2">
          Holo<span className="text-white">Gesture</span> Control
        </h1>
        <p className="text-slate-400">Real-time AI Hand Tracking Dashboard</p>
      </header>

      <div className="w-full max-w-4xl grid grid-cols-1 md:grid-cols-[1fr_300px] gap-8">
        
        {/* Camera Feed */}
        <div className="relative bg-slate-900 border border-slate-800 rounded-3xl overflow-hidden aspect-video shadow-2xl">
          <video 
            ref={videoRef} 
            autoPlay 
            playsInline 
            muted 
            className="absolute inset-0 w-full h-full object-cover transform scale-x-[-1]"
          />
          <canvas 
            ref={canvasRef} 
            width={640} 
            height={480} 
            className="absolute inset-0 w-full h-full object-cover transform scale-x-[-1] pointer-events-none"
          />
          
          {/* Overlay Status */}
          <div className="absolute top-4 right-4 bg-black/60 backdrop-blur-md px-4 py-2 rounded-full border border-white/10 flex items-center gap-2">
            <div className={`w-2.5 h-2.5 rounded-full ${isConnected ? 'bg-emerald-500 animate-pulse' : 'bg-rose-500'}`}></div>
            <span className="text-xs font-bold tracking-widest uppercase">{isConnected ? 'Server Connected' : 'Connecting...'}</span>
          </div>
        </div>

        {/* Dashboard Side Panel */}
        <div className="flex flex-col gap-6">
          <div className="bg-slate-900 border border-slate-800 rounded-3xl p-6 shadow-xl flex flex-col justify-center items-center text-center h-full">
            <h2 className="text-sm font-bold text-slate-500 uppercase tracking-widest mb-4">Detected Action</h2>
            <div className={`w-full py-8 rounded-2xl border transition-colors duration-300 ${
              gesture !== 'None' && gesture !== 'WAITING...' 
                ? 'bg-emerald-500/10 border-emerald-500/50 text-emerald-400 shadow-[0_0_30px_rgba(16,185,129,0.2)]' 
                : 'bg-slate-800 border-slate-700 text-slate-400'
            }`}>
              <p className="text-3xl font-black">{gesture}</p>
            </div>
          </div>

          <div className="bg-slate-900 border border-slate-800 rounded-3xl p-6 shadow-xl">
            <h3 className="text-sm font-bold text-slate-300 mb-4 border-b border-slate-800 pb-2">Supported Gestures</h3>
            <ul className="space-y-3 text-sm text-slate-400">
              <li className="flex items-center gap-3">
                <span className="w-8 h-8 rounded-lg bg-slate-800 flex items-center justify-center border border-slate-700 text-lg">✋</span>
                <span>Open Hand → Play/Pause</span>
              </li>
              <li className="flex items-center gap-3">
                <span className="w-8 h-8 rounded-lg bg-slate-800 flex items-center justify-center border border-slate-700 text-lg">✊</span>
                <span>Fist → None</span>
              </li>
              <li className="flex items-center gap-3">
                <span className="w-8 h-8 rounded-lg bg-slate-800 flex items-center justify-center border border-slate-700 text-lg">👉</span>
                <span>Point Right → Next</span>
              </li>
              <li className="flex items-center gap-3">
                <span className="w-8 h-8 rounded-lg bg-slate-800 flex items-center justify-center border border-slate-700 text-lg">👈</span>
                <span>Point Left → Previous</span>
              </li>
            </ul>
          </div>
        </div>

      </div>
    </div>
  );
}
