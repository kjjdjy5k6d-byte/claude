import "@fontsource/barlow-condensed/latin-600.css";
import "@fontsource/barlow-condensed/latin-ext-600.css";
import { useEffect, useLayoutEffect, useRef, useState } from "react";
import { AbsoluteFill, Audio, continueRender, delayRender, interpolate, staticFile, useCurrentFrame } from "remotion";
import { sahneKur, type Sahne } from "./sahne";
import { ALTYAZI, FPS, T } from "./zaman";

const FONT = "'Barlow Condensed', sans-serif";

export const Bolum1 = () => {
  const frame = useCurrentFrame();
  const t = frame / FPS;
  const canvas = useRef<HTMLCanvasElement>(null);
  const sahne = useRef<Sahne | null>(null);
  const [bekle] = useState(() => delayRender("yazı tipi"));

  const [hazir, setHazir] = useState(false);
  useEffect(() => {
    Promise.all([
      document.fonts.load(`600 90px 'Barlow Condensed'`, "Aa"),
      document.fonts.load(`600 90px 'Barlow Condensed'`, "ğşİı"),
    ]).then(() => { setHazir(true); continueRender(bekle); });
  }, [bekle]);

  useLayoutEffect(() => {
    if (!hazir) return;
    if (!sahne.current) sahne.current = sahneKur(canvas.current!);
    sahne.current.ciz(t);
  }, [t, hazir]);

  const alt = ALTYAZI.find(([a, b]) => t >= a && t < b);
  // Göz kapakları: açılışta aralanır, iki kez kırpılır
  const kirp = (m: number) => interpolate(Math.abs(t - m), [0, 0.11], [1, 0], { extrapolateRight: "clamp" });
  const kapak = Math.max(interpolate(t, [0, 0.3], [0.55, 0], { extrapolateRight: "clamp" }), kirp(8.55), kirp(15.05));
  const karanlik = t >= T.karanlik;

  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <canvas ref={canvas} width={1080} height={1920} style={{ width: "100%", height: "100%", opacity: karanlik ? 0 : 1 }} />
      {[0, 1].map((alttaki) => (
        <div key={alttaki} style={{
          position: "absolute", left: "-20%", right: "-20%", height: 1100, background: "#050407",
          borderRadius: alttaki ? "50% 50% 0 0 / 14% 14% 0 0" : "0 0 50% 50% / 0 0 14% 14%",
          [alttaki ? "bottom" : "top"]: -1120 + kapak * 1130,
        }} />
      ))}
      {alt && (
        <div style={{
          position: "absolute", left: 90, right: 150, top: 1290, fontFamily: FONT, fontWeight: 600, fontSize: 96,
          lineHeight: 1.02, color: "#fff6e4", whiteSpace: "pre-line", textShadow: "0 0 22px rgba(0,0,0,.85), 0 4px 6px rgba(0,0,0,.9)",
          opacity: interpolate(t, [alt[0], alt[0] + 0.12], [0, 1], { extrapolateRight: "clamp" }),
        }}>{alt[2]}</div>
      )}
      {t >= T.karanlik + 0.7 && (
        <AbsoluteFill style={{ justifyContent: "center", padding: "0 90px", fontFamily: FONT, fontWeight: 600, color: "#fff6e4" }}>
          <div style={{ fontSize: 190, lineHeight: 0.92 }}>Yanlış<br />Daire</div>
          <div style={{ fontSize: 62, marginTop: 40, color: "#e8a24a", opacity: interpolate(t, [30.5, 30.8], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) }}>
            2. bölüm: Banyo
          </div>
        </AbsoluteFill>
      )}
      <Audio src={staticFile("ses.wav")} />
    </AbsoluteFill>
  );
};
