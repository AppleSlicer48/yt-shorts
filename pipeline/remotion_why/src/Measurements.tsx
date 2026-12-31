import * as THREE from "three";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { cameraAt, HOLE, LID, lidPose, warp } from "./motion";

type P3 = [number, number, number];
const useProject = () => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const t = warp(frame / fps);
  const cam = cameraAt(t, width / height);
  return {
    t,
    at: (p: P3) => {
      const v = new THREE.Vector3(...p).project(cam);
      return [((v.x + 1) / 2) * width, ((1 - v.y) / 2) * height] as const;
    },
  };
};

// An arrow between two points of the 3D scene that grows out from its middle.
const Ruler: React.FC<{ a: P3; b: P3; from: number; to: number; color: string; label: string; big?: boolean; dx?: number; dy?: number }> = ({
  a, b, from, to, color, label, big, dx = 0, dy = 0,
}) => {
  const { t, at } = useProject();
  if (t < from || t > to) return null;
  const grow = interpolate(t, [from, from + 0.38], [0, 1], { extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
  const pop = interpolate(t, [from + 0.12, from + 0.42], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.back(2)) });
  const fade = interpolate(t, [to - 0.12, to], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const [ax, ay] = at(a);
  const [bx, by] = at(b);
  const mx = (ax + bx) / 2;
  const my = (ay + by) / 2;
  const x1 = mx + (ax - mx) * grow;
  const y1 = my + (ay - my) * grow;
  const x2 = mx + (bx - mx) * grow;
  const y2 = my + (by - my) * grow;
  const len = Math.hypot(x2 - x1, y2 - y1);
  const ang = (Math.atan2(y2 - y1, x2 - x1) * 180) / Math.PI;
  const w = big ? 18 : 14;
  const h = Math.min(big ? 46 : 38, len / 2);
  const arrow = `M ${h} ${-h * 0.72} L 0 0 L ${h} ${h * 0.72} M 4 0 L ${len - 4} 0 M ${len - h} ${-h * 0.72} L ${len} 0 L ${len - h} ${h * 0.72}`;
  return (
    <AbsoluteFill style={{ opacity: fade }}>
      <svg width={1080} height={1920}>
        <g transform={`translate(${x1} ${y1}) rotate(${ang})`} fill="none" strokeLinecap="round" strokeLinejoin="round">
          <path d={arrow} stroke="#141a2b" strokeWidth={w + 14} />
          <path d={arrow} stroke={color} strokeWidth={w} />
        </g>
      </svg>
      <div
        style={{
          position: "absolute",
          left: mx + dx,
          top: my + dy,
          translate: "-50% -50%",
          scale: String(pop),
          backgroundColor: color,
          color: "#141a2b",
          border: "7px solid #141a2b",
          borderRadius: 30,
          padding: big ? "6px 34px" : "4px 26px",
          fontFamily: "Mont",
          fontWeight: 900,
          fontSize: big ? 92 : 70,
          lineHeight: 1.15,
          whiteSpace: "nowrap",
        }}
      >
        {label}
      </div>
    </AbsoluteFill>
  );
};

// The ring that draws itself around the lid on the word "round".
const RoundRing: React.FC<{ from: number; to: number }> = ({ from, to }) => {
  const { t, at } = useProject();
  if (t < from || t > to) return null;
  const n = 96;
  const pts = Array.from({ length: n + 1 }, (_, i) => {
    const a = -Math.PI / 2 + (i / n) * Math.PI * 2;
    return at([Math.cos(a) * (LID + 0.42), 0.02, Math.sin(a) * (LID + 0.42)]);
  });
  const d = pts.map((p, i) => `${i ? "L" : "M"} ${p[0].toFixed(1)} ${p[1].toFixed(1)}`).join(" ");
  const p = interpolate(t, [from, from + 0.33], [0, 1], { extrapolateRight: "clamp", easing: Easing.inOut(Easing.cubic) });
  return (
    <svg width={1080} height={1920} style={{ position: "absolute" }}>
      {([["#141a2b", 30], ["#ffd23c", 17]] as [string, number][]).map(([c, w]) => (
        <path key={c} d={d} pathLength={1} strokeDasharray={`${p} 2`} fill="none" stroke={c} strokeWidth={w} strokeLinecap="round" />
      ))}
    </svg>
  );
};

// Dashed lines that show the lid never leaves its width while it turns.
const Guides: React.FC<{ from: number; to: number; y: number }> = ({ from, to, y }) => {
  const { t, at } = useProject();
  if (t < from || t > to) return null;
  const p = interpolate(t, [from, from + 0.4], [0, 1], { extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
  return (
    <svg width={1080} height={1920} style={{ position: "absolute" }}>
      {[-1, 1].map((s) => {
        const [x1, y1] = at([s * LID, y, 0]);
        const [x2, y2] = at([s * LID, y - (LID + 0.55) * p, 0]);
        return <line key={s} x1={x1} y1={y1} x2={x2} y2={y2} stroke="#ffd23c" strokeWidth={9} strokeDasharray="26 20" strokeLinecap="round" />;
      })}
    </svg>
  );
};

export const Measurements: React.FC = () => {
  const { t } = useProject();
  const h = HOLE;
  const q = lidPose(t);
  const y = q.y + LID + 0.24;
  return (
    <>
      <RoundRing from={2.14} to={2.65} />
      <Ruler a={[-h, -0.1, h * 0.55]} b={[h, -0.1, h * 0.55]} from={4.6} to={5.5} color="#ffffff" label="24 in" dy={96} />
      <Ruler a={[-h, -0.1, h]} b={[h, -0.1, -h]} from={5.52} to={6.72} color="#ffd23c" label="34 in" big />
      <Guides from={9.55} to={12.36} y={y} />
      <Ruler a={[-LID, y, 0]} b={[LID, y, 0]} from={9.5} to={12.36} color="#ffd23c" label="26 in" dy={-88} big />
      <Ruler a={[-h, -0.1, 0]} b={[h, -0.1, 0]} from={11.0} to={12.36} color="#ffffff" label="24 in" />
    </>
  );
};
