import React, { useState, useEffect, useRef } from "react";

export default function RelaxMode({ onClose, playlistInfo }) {
  const [minutes, setMinutes] = useState(10);
  const [seconds, setSeconds] = useState(0);
  const [isActive, setIsActive] = useState(true);
  const canvasRef = useRef(null);
  
  // Default fallback YouTube video for jazz study beats
  const embedUrl = playlistInfo?.embed_url || "https://www.youtube.com/embed/jfKfPfyJRdk";
  const title = playlistInfo?.title || "Lofi Jazz study beats";

  // 1. Pomodoro Focus Timer
  useEffect(() => {
    let interval = null;
    if (isActive) {
      interval = setInterval(() => {
        if (seconds > 0) {
          setSeconds(seconds - 1);
        }
        if (seconds === 0) {
          if (minutes === 0) {
            setIsActive(false);
            clearInterval(interval);
          } else {
            setMinutes(minutes - 1);
            setSeconds(59);
          }
        }
      }, 1000);
    } else {
      clearInterval(interval);
    }
    return () => clearInterval(interval);
  }, [isActive, seconds, minutes]);

  // 2. Calming Wave Canvas Animation
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    let animationId;
    
    // Resize canvas
    const resizeCanvas = () => {
      canvas.width = canvas.parentElement.clientWidth;
      canvas.height = canvas.parentElement.clientHeight;
    };
    resizeCanvas();
    window.addEventListener("resize", resizeCanvas);

    let angle = 0;
    const render = () => {
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      
      // Draw smooth shifting gradient sine waves
      ctx.lineWidth = 2;
      
      const numWaves = 3;
      for (let i = 0; i < numWaves; i++) {
        ctx.beginPath();
        const offset = i * 40;
        const amplitude = 30 - i * 5;
        const frequency = 0.005 - i * 0.001;
        const speed = 0.02 + i * 0.005;
        
        // Colors from cyan to purple with opacity
        const opacity = 0.15 - (i * 0.03);
        ctx.strokeStyle = `rgba(168, 85, 247, ${opacity})`;
        if (i === 1) ctx.strokeStyle = `rgba(6, 182, 212, ${opacity})`;
        
        for (let x = 0; x < canvas.width; x++) {
          const y = canvas.height / 2 + 
                    Math.sin(x * frequency + angle * speed + offset) * amplitude + 
                    Math.cos(x * 0.002 + angle * 0.01) * 10;
          if (x === 0) {
            ctx.moveTo(x, y);
          } else {
            ctx.lineTo(x, y);
          }
        }
        ctx.stroke();
      }
      
      angle += 1;
      animationId = requestAnimationFrame(render);
    };
    
    render();
    
    return () => {
      cancelAnimationFrame(animationId);
      window.removeEventListener("resize", resizeCanvas);
    };
  }, []);

  const formatTime = (m, s) => {
    return `${m.toString().padStart(2, "0")}:${s.toString().padStart(2, "0")}`;
  };

  const handleQuickTimer = (mins) => {
    setMinutes(mins);
    setSeconds(0);
    setIsActive(true);
  };

  return (
    <div className="glass-panel" style={{
      position: "relative",
      padding: "24px",
      display: "flex",
      flexDirection: "column",
      alignItems: "center",
      justifyContent: "space-between",
      height: "100%",
      minHeight: "450px",
      overflow: "hidden",
      gap: "20px"
    }}>
      {/* Wave Background Canvas */}
      <canvas 
        ref={canvasRef} 
        style={{
          position: "absolute",
          top: 0,
          left: 0,
          width: "100%",
          height: "100%",
          zIndex: 0,
          pointerEvents: "none"
        }}
      />

      {/* Top Header */}
      <div style={{
        zIndex: 1,
        width: "100%",
        display: "flex",
        justifyContent: "space-between",
        alignItems: "center"
      }}>
        <div style={{ display: "flex", alignItems: "center", gap: "8px" }}>
          <span style={{
            width: "8px",
            height: "8px",
            background: "var(--accent-cyan)",
            borderRadius: "50%",
            animation: "pulseGlow 1.5s infinite"
          }} />
          <span style={{ fontSize: "0.9rem", fontWeight: 600, color: "var(--color-text-muted)" }}>
            RELAX MODE
          </span>
        </div>
        <button onClick={onClose} className="glow-btn-outline" style={{ padding: "6px 12px", borderRadius: "8px", fontSize: "0.8rem" }}>
          Back to Chat
        </button>
      </div>

      {/* Focus Timer Display */}
      <div style={{ zIndex: 1, textAlign: "center", marginTop: "10px" }}>
        <div style={{
          fontFamily: "var(--font-mono)",
          fontSize: "4.5rem",
          fontWeight: 700,
          background: "linear-gradient(to right, #ffffff, var(--color-text-muted))",
          WebkitBackgroundClip: "text",
          WebkitTextFillColor: "transparent",
          letterSpacing: "-2px",
          lineHeight: "1"
        }}>
          {formatTime(minutes, seconds)}
        </div>
        <div style={{ color: "var(--accent-cyan)", fontSize: "0.85rem", fontWeight: 600, marginTop: "8px" }}>
          {isActive ? "FOCUS SESSION IN PROGRESS" : "SESSION COMPLETE"}
        </div>
        
        {/* Quick select presets */}
        <div style={{ display: "flex", gap: "8px", marginTop: "16px", justifyContent: "center" }}>
          {[5, 10, 25].map((preset) => (
            <button 
              key={preset}
              onClick={() => handleQuickTimer(preset)}
              style={{
                background: "rgba(255, 255, 255, 0.03)",
                border: "1px solid var(--border-subtle)",
                borderRadius: "6px",
                padding: "4px 10px",
                fontSize: "0.75rem",
                color: "var(--color-text-muted)",
                cursor: "pointer"
              }}
            >
              {preset}m
            </button>
          ))}
          <button 
            onClick={() => setIsActive(!isActive)}
            style={{
              background: isActive ? "rgba(244, 63, 94, 0.1)" : "rgba(16, 185, 129, 0.1)",
              border: `1px solid ${isActive ? "var(--accent-rose)" : "var(--accent-emerald)"}`,
              borderRadius: "6px",
              padding: "4px 10px",
              fontSize: "0.75rem",
              color: isActive ? "#fda4af" : "#a7f3d0",
              cursor: "pointer"
            }}
          >
            {isActive ? "Pause" : "Start"}
          </button>
        </div>
      </div>

      {/* YouTube Embedded Audio Player */}
      <div style={{
        zIndex: 1,
        width: "100%",
        maxWidth: "480px",
        height: "80px",
        background: "rgba(10, 11, 16, 0.6)",
        border: "1px solid var(--border-subtle)",
        borderRadius: "14px",
        overflow: "hidden",
        display: "flex",
        alignItems: "center"
      }}>
        {/* Hidden but playing Iframe or small layout */}
        <div style={{ flex: 1, display: "flex", flexDirection: "column", padding: "12px 16px", justifyContent: "center" }}>
          <span style={{ fontSize: "0.8rem", color: "var(--accent-purple)", fontWeight: 600 }}>AMBIENT SOURCE</span>
          <span style={{ fontSize: "0.9rem", fontWeight: 500, whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis", marginTop: "2px" }}>
            {title}
          </span>
        </div>
        
        {/* Load YT Player inside an hidden-ish box for audio-only feel */}
        <div style={{ width: "120px", height: "80px", opacity: 0.8 }}>
          <iframe 
            width="100%" 
            height="100%" 
            src={embedUrl} 
            title="Ambient Music Player" 
            frameBorder="0" 
            allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" 
            referrerPolicy="strict-origin-when-cross-origin" 
            allowFullScreen
          />
        </div>
      </div>
    </div>
  );
}
