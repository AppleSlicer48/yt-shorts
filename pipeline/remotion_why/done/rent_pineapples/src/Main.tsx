import { loadFont } from "@remotion/fonts";
import { useEffect, useState } from "react";
import { AbsoluteFill, continueRender, delayRender, Easing, interpolate, staticFile, useCurrentFrame } from "remotion";
import { Captions } from "./Captions";
import { World } from "./World";

const font = loadFont({ family: "Mont", url: staticFile("Montserrat.ttf"), weight: "100 900" });

const Price: React.FC = () => {
  const t = useCurrentFrame() / 30;
  if (t < 12.5 || t > 14.22) return null;
  const s = interpolate(t, [12.5, 12.78], [0.3, 1], { extrapolateRight: "clamp", easing: Easing.out(Easing.back(2.4)) });
  return (
    <AbsoluteFill style={{ alignItems: "center", top: 150 }}>
      <div style={{ scale: String(s * (1 + 0.02 * Math.sin(t * 8))), rotate: `${-3 + 2 * Math.sin(t * 5)}deg`, backgroundColor: "#ffd23c", color: "#141a2b", border: "10px solid #141a2b", borderRadius: 44, padding: "4px 46px", fontFamily: "Mont", fontWeight: 900, fontSize: 150, lineHeight: 1.15 }}>$8,000</div>
    </AbsoluteFill>
  );
};
export const Main: React.FC = () => {
  const [ok, setOk] = useState(false);
  const [h] = useState(() => delayRender("font"));
  useEffect(() => {
    font.then(() => document.fonts.load("900 80px Mont")).then(() => { setOk(true); continueRender(h); });
  }, [h]);
  return (
    <AbsoluteFill style={{ backgroundColor: "#bfe6f5" }}>
      {ok ? <World /> : null}
      <Price />
      <Captions />
    </AbsoluteFill>
  );
};
