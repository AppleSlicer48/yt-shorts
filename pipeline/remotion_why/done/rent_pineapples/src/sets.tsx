import { useMemo } from "react";
import { random } from "remotion";
import * as THREE from "three";
import { Ball, Box, canvasTexture, Cyl, k, Lathe, Limb, Mat, Pineapple, type V3 } from "./kit";

const useTex = (w: number, h: number, draw: (c: CanvasRenderingContext2D) => void, rep?: [number, number]) => useMemo(() => canvasTexture(w, h, draw, rep), []);
export const Plane: React.FC<{ p: V3; w: number; h: number; map?: THREE.Texture; c?: string; rot?: V3; glow?: boolean }> = ({ p, w, h, map, c = "#ffffff", rot = [0, 0, 0], glow }) => (
  <mesh position={p} rotation={rot} receiveShadow>
    <planeGeometry args={[w, h]} />
    {glow ? <meshBasicMaterial map={map ?? null} color={c} /> : <meshStandardMaterial map={map ?? null} color={c} roughness={0.9} />}
  </mesh>
);
export const textTex = (txt: string, bg: string, fg: string, w = 1024, h = 360, size = 200, edge = "#141a2b") =>
  canvasTexture(w, h, (c) => {
    c.fillStyle = bg;
    c.fillRect(0, 0, w, h);
    c.strokeStyle = edge;
    c.lineWidth = 20;
    c.beginPath();
    c.roundRect(24, 24, w - 48, h - 48, 40);
    c.stroke();
    c.fillStyle = fg;
    c.font = `900 ${size}px Mont`;
    c.textAlign = "center";
    c.textBaseline = "middle";
    c.fillText(txt, w / 2, h / 2 + size * 0.04);
  });

/** board that flips from one text to another; flip 0..1 */
export const Sign: React.FC<{ p: V3; flip: number; a: string; b: string; s?: number; rot?: number }> = ({ p, flip, a, b, s = 1, rot = 0 }) => {
  const A = useMemo(() => textTex(a, "#ffffff", "#e23b52", 1024, 340, a.length > 9 ? 108 : 150), [a]);
  const B = useMemo(() => textTex(b, "#ffd23c", "#141a2b", 1024, 340, 150), [b]);
  return (
    <group position={p} rotation={[flip * Math.PI, 0, rot]} scale={s}>
      <Box s={[2.16, 0.74, 0.1]} r={0.05} c="#8a5a34" />
      <Plane p={[0, 0, 0.052]} w={2.04} h={0.64} map={A} />
      <Plane p={[0, 0, -0.052]} w={2.04} h={0.64} map={B} rot={[Math.PI, 0, 0]} />
    </group>
  );
};

export const Shop: React.FC<{ rented?: boolean }> = () => {
  const wall = useTex(512, 512, (c) => {
    c.fillStyle = "#3fb0a6";
    c.fillRect(0, 0, 512, 512);
    c.fillStyle = "#4bbfb4";
    for (let i = 0; i < 4; i++) c.fillRect(i * 128, 0, 64, 512);
  }, [4, 1]);
  const wood = useTex(1024, 256, (c) => {
    c.fillStyle = "#c98a4e";
    c.fillRect(0, 0, 1024, 256);
    for (let i = 0; i < 90; i++) {
      c.strokeStyle = `rgba(110,62,25,${0.08 + 0.16 * random(`w${i}`)})`;
      c.lineWidth = 1 + 3 * random(`l${i}`);
      const y = random(`y${i}`) * 256;
      c.beginPath();
      c.moveTo(0, y);
      c.bezierCurveTo(300, y + 14, 700, y - 14, 1024, y);
      c.stroke();
    }
  }, [1, 1]);
  const name = useMemo(() => textTex("PINEAPPLES", "#7b3f22", "#ffe08a", 1400, 300, 170, "#ffcf5a"), []);
  return (
    <group>
      <Plane p={[0, 3, -4]} w={16} h={12} map={wall} />
      <Box p={[0, -0.35, 0.2]} s={[12, 0.7, 3.4]} c="#d79a5c" map={wood} r={0.08} />
      <Box p={[0, -2.2, 0]} s={[11.4, 3.2, 2.8]} c="#a5653a" map={wood} />
      <Box p={[0, 4.15, -3.5]} s={[3.9, 0.95, 0.16]} c="#7b3f22" />
      <Plane p={[0, 4.15, -3.41]} w={3.7} h={0.78} map={name} />
      {[-1, 1].map((q) => (
        <group key={q} position={[q * 2.35, 0, -3.1]}>
          {[0.55, 2.35].map((y, j) => (
            <group key={y}>
              <Box p={[0, y, 0]} s={[2.1, 0.14, 1.0]} c="#b87440" map={wood} />
              <group position={[q * -0.1, y + 0.07, 0.1]} rotation={[0, q * -0.35, 0]}>
                <Pineapple s={0.4} bow={false} mood={{ m: j ? "smile" : "flat", x: -q * 0.8, y: 0.1, lid: j ? 0 : 0.55 }} />
              </group>
            </group>
          ))}
        </group>
      ))}
      {/* cushion */}
      <mesh position={[0, 0.17, 0.1]} scale={[1.28, 0.27, 1.12]} castShadow receiveShadow>
        <sphereGeometry args={[1, 48, 28]} />
        <Mat c="#c4253f" rough={0.85} />
      </mesh>
      <mesh position={[0, 0.17, 0.1]} rotation={[Math.PI / 2, 0, 0]} scale={[1.27, 1.11, 1]}>
        <torusGeometry args={[1, 0.045, 12, 64]} />
        <Mat c="#ffcf5a" metal={0.3} rough={0.4} />
      </mesh>
      {[-1, 1].map((q) => (
        <group key={q} position={[q * 1.33, 0.13, 0.35]}>
          <Ball s={0.1} c="#ffcf5a" />
          <Cyl p={[q * 0.04, -0.12, 0.06]} a={0.05} b={0.1} h={0.22} c="#ffb83a" />
        </group>
      ))}
      {/* bell + coins on the counter */}
      <Ball p={[-1.75, 0.16, 0.9]} s={[0.26, 0.2, 0.26]} c="#ffcf5a" metal={0.5} rough={0.25} />
      <Cyl p={[-1.75, 0.02, 0.9]} a={0.32} h={0.06} c="#3a2a22" />
      <Ball p={[-1.75, 0.38, 0.9]} s={0.05} c="#3a2a22" />
      {[0, 1, 2].map((i) => <Cyl key={i} p={[1.75 + i * 0.02, 0.04 + i * 0.07, 0.95]} a={0.19} h={0.06} c="#ffc93a" metal={0.45} rough={0.3} />)}
    </group>
  );
};

export const Ballroom: React.FC<{ y?: number; c?: string; c2?: string }> = ({ y = 0, c = "#8fb4e8", c2 = "#7ea5dd" }) => {
  const floor = useTex(512, 512, (x) => {
    for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) {
      x.fillStyle = (i + j) % 2 ? "#f3ead9" : "#c8a27c";
      x.fillRect(i * 64, j * 64, 64, 64);
    }
  }, [3, 2]);
  return (
    <group position={[0, y, 0]}>
      <Plane p={[0, 0, -1]} w={24} h={14} rot={[-Math.PI / 2, 0, 0]} map={floor} />
      <Plane p={[0, 4, -5.5]} w={24} h={14} c={c} />
      {[-7.5, -4.5, -1.5, 1.5, 4.5, 7.5].map((x) => (
        <group key={x} position={[x, 0, -5]}>
          <Cyl p={[0, 3.2, 0]} a={0.3} h={6.4} c="#fff7ea" />
          <Cyl p={[0, 0.2, 0]} a={0.45} h={0.4} c="#ffd56b" metal={0.25} rough={0.4} />
          <Cyl p={[0, 5.6, 0]} a={0.5} b={0.34} h={0.4} c="#ffd56b" metal={0.25} rough={0.4} />
        </group>
      ))}
      {[-6, -3, 0, 3, 6].map((x) => (
        <group key={x} position={[x, 2.9, -5.35]}>
          <Box s={[1.9, 3.5, 0.15]} c="#ffd56b" metal={0.2} rough={0.45} r={0.1} />
          <Box p={[0, 0, 0.06]} s={[1.6, 3.2, 0.12]} c={c2} r={0.08} />
          <Box p={[0, 0, 0.1]} s={[1.3, 2.9, 0.1]} c="#24386e" glow="#2c4a92" gi={0.5} r={0.06} />
          {[-0.3, 0.35, 0.1, -0.42].map((sx, i) => <Ball key={i} p={[sx, 1 - i * 0.55, 0.16]} s={0.045} c="#fff" glow="#fff6c8" shadow={false} />)}
          <Box p={[0, 0, 0.16]} s={[0.06, 2.9, 0.06]} c="#fff7ea" />
          <Box p={[0, 0.3, 0.16]} s={[1.3, 0.06, 0.06]} c="#fff7ea" />
          {[-1, 1].map((q) => <Lathe key={q} p={[q * 0.85, -1.9, 0.25]} pts={[[0.3, 0], [0.24, 0.9], [0.12, 1.5], [0.26, 2.4], [0.34, 3.7]]} c="#d33a56" rough={0.9} />)}
        </group>
      ))}
      <group position={[0, 5.5, -2.6]}>
        <Cyl p={[0, 1.2, 0]} a={0.04} h={2.4} c="#ffd56b" />
        <mesh rotation={[Math.PI / 2, 0, 0]}><torusGeometry args={[1.1, 0.07, 10, 48]} /><Mat c="#ffd56b" metal={0.4} rough={0.3} /></mesh>
        {Array.from({ length: 8 }, (_, i) => {
          const a = (i / 8) * Math.PI * 2;
          return <group key={i} position={[Math.sin(a) * 1.1, 0, Math.cos(a) * 1.1]}><Cyl p={[0, 0.2, 0]} a={0.06} h={0.34} c="#fffaf0" /><Ball p={[0, 0.48, 0]} s={[0.08, 0.15, 0.08]} c="#ffd36b" glow="#ffb52b" gi={1.4} shadow={false} /><Ball p={[0, -0.2, 0]} s={[0.07, 0.13, 0.07]} c="#e8f6ff" rough={0.1} /></group>;
        })}
      </group>
    </group>
  );
};
export const Candle: React.FC<{ p: V3; t: number }> = ({ p, t }) => (
  <group position={p}>
    <Lathe pts={[[0.3, 0], [0.28, 0.05], [0.07, 0.15], [0.06, 0.6], [0.14, 0.7], [0.12, 0.75]]} c="#ffd56b" metal={0.45} rough={0.3} />
    <Cyl p={[0, 1.05, 0]} a={0.075} h={0.65} c="#fffaf0" />
    <Ball p={[0.01 * Math.sin(t * 13), 1.5, 0]} s={[0.07, 0.16 + 0.015 * Math.sin(t * 21), 0.07]} c="#ffd36b" glow="#ffa51b" gi={1.5} shadow={false} />
  </group>
);
const clothTex = (c: string, trim: string) =>
  canvasTexture(512, 512, (x) => {
    x.fillStyle = c;
    x.fillRect(0, 0, 512, 512);
    x.fillStyle = trim;
    x.globalAlpha = 0.5;
    for (let i = 0; i < 8; i++) for (let j = 0; j < 4; j++) {
      const px = i * 64 + (j % 2) * 32 + 16;
      const py = j * 128 + 64;
      x.beginPath();
      x.moveTo(px, py - 26);
      x.lineTo(px + 13, py);
      x.lineTo(px, py + 26);
      x.lineTo(px - 13, py);
      x.fill();
    }
  }, [2.5, 1]);
/** table whose top is y = 0 */
export const Table: React.FC<{ w?: number; d?: number; c?: string; trim?: string; z?: number }> = ({ w = 11, d = 2.6, c = "#ecdcdf", trim = "#e0748a", z = 0 }) => {
  const cl = useMemo(() => clothTex(c, trim), [c, trim]);
  return (
    <group position={[0, 0, z]}>
      <Box p={[0, -0.08, 0]} s={[w, 0.16, d]} c={c} r={0.07} rough={0.9} />
      <Box p={[0, -1.5, 0]} s={[w - 0.1, 2.8, d - 0.1]} c="#ffffff" map={cl} r={0.07} rough={0.95} />
      <Box p={[0, -0.3, d / 2 - 0.02]} s={[w, 0.12, 0.07]} c={trim} r={0.02} />
      {Array.from({ length: Math.floor(w / 0.42) }, (_, i) => <Ball key={i} p={[(i + 0.5) * 0.42 - w / 2, -0.42, d / 2 - 0.03]} s={[0.1, 0.13, 0.05]} c={trim} shadow={false} />)}
    </group>
  );
};
export const Plate: React.FC<{ p: V3; s?: number; c?: string }> = ({ p, s = 1, c = "#ffffff" }) => (
  <group position={p} scale={s}>
    <Lathe pts={[[0.001, 0.03], [0.6, 0.04], [0.75, 0.1], [1.05, 0.17], [1.08, 0.15], [0.7, 0.0], [0.001, 0]]} c={c} rough={0.25} />
    <mesh rotation={[Math.PI / 2, 0, 0]} position={[0, 0.16, 0]}><torusGeometry args={[1.05, 0.022, 8, 64]} /><Mat c="#ffcf5a" metal={0.4} rough={0.3} /></mesh>
  </group>
);

const FL = Array.from({ length: 130 }, (_, i) => [random(`fx${i}`), random(`fy${i}`), random(`fz${i}`), random(`fs${i}`)]);
export const Snow: React.FC<{ t: number; w?: number; z0?: number; z1?: number }> = ({ t, w = 9, z0 = -3, z1 = 3.5 }) => (
  <group>
    {FL.map(([a, b, c, d], i) => (
      <mesh key={i} position={[(a - 0.5) * w + 0.25 * Math.sin(t * 2 + i), ((((b * 7 - t * (1.3 + d)) % 7) + 7) % 7) - 0.1, z0 + (z1 - z0) * c]} scale={0.035 + 0.04 * d}>
        <sphereGeometry args={[1, 8, 6]} />
        <meshBasicMaterial color="#ffffff" />
      </mesh>
    ))}
  </group>
);
export const Countryside: React.FC = () => (
  <group>
    <Plane p={[0, 0, -4]} w={50} h={30} rot={[-Math.PI / 2, 0, 0]} c="#c3d3ea" />
    {[[-1.6, 2.2, 0.9], [1.9, 2.6, 1.1], [-0.3, 3.9, 1.3], [-2.6, 4.2, 1.2], [2.9, 1.2, 0.8], [1.2, 5.0, 1.0]].map(([x, z, r], i) => <Ball key={`m${i}`} p={[x, -0.05, z]} s={[r, 0.2 * r, r * 0.7]} c="#d6e3f4" shadow={false} />)}
    {[[-6, -2.6, -12, 6], [3, -3, -14, 7], [10, -2.4, -11, 5.4]].map((h, i) => <Ball key={i} p={[h[0], h[1], h[2]]} s={[h[3] * 1.3, h[3], h[3]]} c={["#a9cdb6", "#bcd8cb", "#9dc6ad"][i]} rough={1} shadow={false} />)}
    {/* cottage */}
    <group position={[2.6, 0, -6]} rotation={[0, -0.25, 0]}>
      <Box p={[0, 1, 0]} s={[2.9, 2, 2]} c="#f3e2c4" />
      {[-1, 1].map((q) => <Box key={q} p={[0, 2.55, q * 0.62]} s={[3.3, 0.22, 1.75]} rot={[q * 0.72, 0, 0]} c="#fbfdff" r={0.1} />)}
      <Box p={[0, 2.3, 0]} s={[2.8, 0.9, 1.1]} c="#e6cfa8" />
      <Box p={[0.9, 3.3, 0]} s={[0.4, 1, 0.4]} c="#b5614a" />
      <Box p={[0.05, 0.7, 1]} s={[0.65, 1.4, 0.1]} c="#7a4a2c" />
      {[-0.9, 0.95].map((x) => <Box key={x} p={[x, 1.1, 1]} s={[0.62, 0.62, 0.1]} c="#ffdf8a" glow="#ffc34a" gi={0.5} />)}
    </group>
    {[[-3.4, -5], [-5, -7], [-1.8, -8], [6.2, -6.5]].map(([x, z], i) => (
      <group key={i} position={[x, 0, z]}>
        <Cyl p={[0, 0.3, 0]} a={0.14} h={0.6} c="#7a5236" />
        {[0, 1, 2].map((j) => (
          <group key={j} position={[0, 0.95 + j * 0.65, 0]}>
            <mesh castShadow><coneGeometry args={[0.95 - j * 0.24, 1.1, 24]} /><Mat c="#4d9a74" rough={0.9} /></mesh>
            <mesh position={[0, 0.25, 0]}><coneGeometry args={[0.55 - j * 0.14, 0.64, 24]} /><Mat c="#ffffff" rough={0.9} /></mesh>
          </group>
        ))}
      </group>
    ))}
    {[-3, -2, -1, 0, 1, 2, 3].map((i) => <group key={i} position={[i * 0.95, 0, -3.2]}><Box p={[0, 0.45, 0]} s={[0.16, 0.95, 0.12]} c="#c69a6c" /><Ball p={[0, 0.94, 0]} s={[0.13, 0.07, 0.11]} c="#ffffff" /></group>)}
    <Box p={[0, 0.6, -3.2]} s={[6.6, 0.1, 0.08]} c="#c69a6c" />
  </group>
);
export const Greenhouse: React.FC<{ t: number; glow?: number }> = ({ t, glow = 1 }) => {
  const W = 2.15;
  const fl = 0.85 + 0.15 * Math.sin(t * 17) * Math.sin(t * 7.3);
  const bar = { c: "#ffffff", rough: 0.5 };
  return (
    <group>
      <Box p={[0, 0.03, -0.9]} s={[W * 2 + 0.2, 0.12, 3.4]} c="#b98a5f" />
      <mesh position={[0, 1.75, -2.5]}><planeGeometry args={[W * 2, 3.5]} /><meshStandardMaterial color="#bfe8dd" transparent opacity={0.35} roughness={0.1} depthWrite={false} /></mesh>
      {[-1, 1].map((q) => (
        <group key={q}>
          <mesh position={[q * W, 1.75, -0.9]} rotation={[0, Math.PI / 2, 0]}><planeGeometry args={[3.2, 3.5]} /><meshStandardMaterial color="#d3f3ea" transparent opacity={0.3} roughness={0.1} side={THREE.DoubleSide} depthWrite={false} /></mesh>
          <mesh position={[q * W * 0.5, 4.15, -0.9]} rotation={[Math.PI / 2, q * 0.54, 0]}><planeGeometry args={[W * 1.17, 3.3]} /><meshStandardMaterial color="#e2f8f2" transparent opacity={0.4} roughness={0.1} side={THREE.DoubleSide} depthWrite={false} /></mesh>
          {[0.7, -0.9, -2.5].map((z) => <Limb key={z} a={[q * W, 0, z]} b={[q * W, 3.5, z]} r={0.07} {...bar} />)}
          {[0.7, -0.9, -2.5].map((z) => <Limb key={z} a={[q * W, 3.5, z]} b={[0, 4.8, z]} r={0.07} {...bar} />)}
          <Limb a={[q * W, 3.5, 0.7]} b={[q * W, 3.5, -2.5]} r={0.07} {...bar} />
          <Limb a={[q * W, 1.75, 0.7]} b={[q * W, 1.75, -2.5]} r={0.045} {...bar} />
        </group>
      ))}
      <Limb a={[0, 4.8, 0.7]} b={[0, 4.8, -2.5]} r={0.09} {...bar} />
      <Limb a={[-W, 3.5, 0.7]} b={[W, 3.5, 0.7]} r={0.055} {...bar} />
      {[-0.72, 0.72].map((x) => <Limb key={x} a={[x, 0, -2.5]} b={[x, 4.3, -2.5]} r={0.045} {...bar} />)}
      <Limb a={[-W, 1.75, -2.5]} b={[W, 1.75, -2.5]} r={0.045} {...bar} />
      {/* stove */}
      <group position={[1.35, 0.1, -1.2]}>
        <Box p={[0, 0.65, 0]} s={[0.95, 1.1, 0.8]} c="#3d4556" rough={0.5} r={0.12} />
        <Box p={[0, 0.58, 0.4]} s={[0.6, 0.52, 0.08]} c="#ff9a2e" glow="#ff7a1a" gi={1.2 * fl * glow} r={0.08} />
        {[-0.15, 0, 0.15].map((x) => <Box key={x} p={[x, 0.58, 0.46]} s={[0.05, 0.54, 0.05]} c="#262c3a" r={0.02} />)}
        <Cyl p={[0, 2.5, -0.1]} a={0.13} h={2.7} c="#3d4556" rough={0.5} />
        <Cyl p={[0, 1.25, 0]} a={0.5} h={0.08} c="#2c3342" />
        <pointLight position={[0, 0.7, 1]} color="#ff9a3c" intensity={9 * fl * glow} distance={6} />
      </group>
      {/* little plants on a shelf */}
      <Box p={[-1.45, 1.0, -1.9]} s={[1.2, 0.1, 0.6]} c="#c98a4e" />
      {[-1.8, -1.4, -1.05].map((x, i) => (
        <group key={x} position={[x, 1.05, -1.9]}>
          <Cyl p={[0, 0.13, 0]} a={0.15} b={0.11} h={0.26} c="#d0693f" />
          <Ball p={[0, 0.4, 0]} s={[0.17, 0.2, 0.17]} c={["#57bb55", "#3fa54a", "#7ccc62"][i]} />
        </group>
      ))}
    </group>
  );
};
export const Pot: React.FC = () => (
  <group>
    <Lathe pts={[[0.001, 0], [0.55, 0.0], [0.72, 0.55], [0.74, 0.6]]} c="#d96f45" rough={0.75} />
    <mesh position={[0, 0.6, 0]} rotation={[Math.PI / 2, 0, 0]} castShadow><torusGeometry args={[0.77, 0.09, 12, 48]} /><Mat c="#e57f54" /></mesh>
    <Cyl p={[0, 0.55, 0]} a={0.72} h={0.06} c="#5b3a26" />
  </group>
);

const HOUSES = [
  { c: "#c9747f", d: "#2f9f83", r: "#5a4a7a" },
  { c: "#6f8fd0", d: "#e3a22e", r: "#4a3f70" },
  { c: "#d9a45e", d: "#c4253f", r: "#5a4a7a" },
];
export const NightStreet: React.FC<{ t: number; gapX: number }> = ({ t, gapX }) => {
  const cob = useTex(512, 512, (c) => {
    c.fillStyle = "#4d5080";
    c.fillRect(0, 0, 512, 512);
    for (let j = 0; j < 8; j++) for (let i = -1; i < 7; i++) {
      c.fillStyle = `hsl(${236 + 14 * random(`q${(i + 7) % 6}${j}`)},24%,${47 + 12 * random(`z${(i + 6) % 6}${j}`)}%)`;
      c.beginPath();
      c.roundRect(i * 85.33 + (j % 2) * 42 + 4, j * 64 + 4, 77, 56, 20);
      c.fill();
    }
  }, [20, 7]);
  return (
  <group>
    <Plane p={[0, 0, 0]} w={60} h={20} rot={[-Math.PI / 2, 0, 0]} map={cob} />
    <Box p={[0, 0.05, -1.3]} s={[60, 0.2, 1.8]} c="#9a9cc0" />
    <Ball p={[2.2, 9.3, -13]} s={1.35} c="#fff4c9" glow="#fff0b8" gi={1} shadow={false} />
    {Array.from({ length: 46 }, (_, i) => <Ball key={i} p={[(random(`sx${i}`) - 0.5) * 34, 5 + random(`sy${i}`) * 9, -14]} s={0.05 + 0.05 * random(`ss${i}`)} c="#fff" glow="#fff" shadow={false} />)}
    {[-2, -1, 0, 1, 2].map((i) => {
      const h = HOUSES[(i + 4) % 3];
      return (
        <group key={i} position={[i * gapX, 0, -4]}>
          <Box p={[0, 3.2, 0]} s={[gapX - 0.25, 6.4, 3]} c={h.c} r={0.1} />
          <Box p={[0, 6.5, 0.1]} s={[gapX - 0.1, 0.3, 3.3]} c="#f4ead8" />
          <mesh position={[0, 7.3, 0]} rotation={[0, Math.PI / 4, 0]} castShadow><coneGeometry args={[gapX * 0.72, 1.6, 4]} /><Mat c={h.r} /></mesh>
          <Box p={[0, 1.35, 1.5]} s={[1.5, 2.7, 0.16]} c="#fff6e6" />
          <Box p={[0, 1.3, 1.56]} s={[1.2, 2.5, 0.12]} c="#ffd98a" glow="#ffbe4a" gi={0.75} />
          <Box p={[-0.78, 1.3, 2.05]} s={[0.12, 2.45, 1.05]} c={h.d} r={0.04} />
          <Box p={[0, 0.14, 2.0]} s={[1.8, 0.28, 0.9]} c="#d8d4e6" />
          {[-1, 1].map((q) => (
            <group key={q}>
              <Box p={[q * (gapX * 0.33), 1.75, 1.5]} s={[1.0, 1.5, 0.14]} c="#fff6e6" />
              <Box p={[q * (gapX * 0.33), 1.75, 1.55]} s={[0.8, 1.3, 0.12]} c="#ffd98a" glow="#ffbe4a" gi={0.7} />
              <Box p={[q * (gapX * 0.33), 4.5, 1.5]} s={[1.0, 1.6, 0.14]} c="#fff6e6" />
              <Box p={[q * (gapX * 0.33), 4.5, 1.55]} s={[0.8, 1.4, 0.12]} c="#ffd98a" glow="#ffbe4a" gi={0.7} />
            </group>
          ))}
          {Array.from({ length: 9 }, (_, j) => {
            const u = j / 8;
            const col = ["#ff6b81", "#ffd23c", "#55d6c2"][j % 3];
            return <Ball key={j} p={[(u - 0.5) * (gapX - 0.6), 3.5 - 0.45 * Math.sin(u * Math.PI), 1.72]} s={0.1} c={col} glow={col} gi={0.55 + 0.45 * Math.sin(t * 9 + j * 2)} shadow={false} />;
          })}
        </group>
      );
    })}
  </group>
  );
};

export const Dining: React.FC = () => {
  const paper = useTex(512, 512, (c) => {
    c.fillStyle = "#2f7d6b";
    c.fillRect(0, 0, 512, 512);
    for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) {
      const x = i * 128 + (j % 2) * 64 + 32;
      const y = j * 128 + 64;
      c.fillStyle = "#3d937f";
      for (const [a, b, r, s] of [[0, -22, 18, 30], [-22, 8, 16, 20], [22, 8, 16, 20], [0, 30, 9, 16]]) {
        c.beginPath();
        c.ellipse(x + a, y + b, r, s, a / 50, 0, 7);
        c.fill();
      }
    }
  }, [4, 3]);
  return (
    <group>
      <Plane p={[0, 2, -5]} w={18} h={12} map={paper} />
      <Box p={[0, -0.6, -4.9]} s={[18, 1.6, 0.15]} c="#f6ecd8" />
      <Box p={[0, 0.25, -4.8]} s={[18, 0.14, 0.2]} c="#ffd56b" />
      {[[-2.1, 2.6, "#e8b04a", "#9ed0f0"], [2.1, 2.6, "#e8b04a", "#f7c6b0"], [0, 3.7, "#e8b04a", "#c9e59a"]].map(([x, y, f, g], i) => (
        <group key={i} position={[x as number, y as number, -4.85]}>
          <Box s={i === 2 ? [1.5, 1.1, 0.14] : [1.15, 1.5, 0.14]} c={f as string} metal={0.25} rough={0.4} />
          <Box p={[0, 0, 0.04]} s={i === 2 ? [1.2, 0.8, 0.12] : [0.87, 1.2, 0.12]} c={g as string} r={0.03} />
          <Ball p={[0, -0.12, 0.1]} s={[0.24, 0.28, 0.04]} c={["#6b8fc9", "#a7629b", "#4fa35a"][i]} shadow={false} />
          <Ball p={[0, 0.2, 0.1]} s={[0.14, 0.15, 0.04]} c={["#f6c6a2", "#8b5a3c", "#ffd23c"][i]} shadow={false} />
        </group>
      ))}
      <Table w={11} d={2.7} c="#e6e0cf" trim="#8fbfa6" />
    </group>
  );
};

export const Fridge: React.FC<{ open: number }> = ({ open }) => (
  <group>
    <Plane p={[0, 2, -3.2]} w={16} h={14} c="#3b4a78" />
    {[-3, 3].map((x) => <Box key={x} p={[x * 1.05, 0.2, -2.2]} s={[2.9, 3.4, 1.6]} c="#56699e" r={0.08} />)}
    {[-3, 3].map((x) => <Box key={x} p={[x * 1.05, 1.98, -2.1]} s={[3, 0.18, 1.8]} c="#dfe6f5" />)}
    <Box p={[3.0, 2.5, -2.0]} s={[1.1, 0.8, 0.7]} c="#ff8a6b" r={0.15} />
    {/* cabinet */}
    <Box p={[0, 2.1, -1.95]} s={[3.5, 6.6, 0.16]} c="#f4f8ff" glow="#dff0ff" gi={0.45 * open} />
    {[-1, 1].map((q) => <Box key={q} p={[q * 1.72, 2.1, -1.0]} s={[0.18, 6.6, 2.0]} c="#f2f6fd" />)}
    <Box p={[0, 5.4, -1]} s={[3.5, 0.2, 2]} c="#f2f6fd" />
    {[-0.08, 2.75].map((y) => <Box key={y} p={[0, y, -1.05]} s={[3.3, 0.1, 1.75]} c="#cfe9f7" rough={0.15} glow="#bfe6ff" gi={0.25 * open} />)}
    <pointLight position={[0, 4.6, 0.4]} color="#fffbe8" intensity={34 * open} distance={12} />
    {/* food */}
    <group position={[-1.1, 0, -1.25]}><Box p={[0, 0.62, 0]} s={[0.66, 1.24, 0.6]} c="#ffffff" /><Box p={[0, 1.35, 0]} s={[0.66, 0.3, 0.3]} c="#ffffff" /><Box p={[0, 0.55, 0.02]} s={[0.68, 0.5, 0.62]} c="#59a8e8" r={0.03} /></group>
    <group position={[1.1, 0, -1.25]}><Cyl p={[0, 0.5, 0]} a={0.33} h={1.0} c="#e2574c" rough={0.2} /><Cyl p={[0, 1.07, 0]} a={0.31} h={0.18} c="#ffd56b" /></group>
    <group position={[-0.8, 2.8, -1.1]}>{[0, 1, 2].map((i) => <Ball key={i} p={[i * 0.42 - 0.2, 0.25, 0]} s={[0.19, 0.24, 0.19]} c="#f8e3c8" />)}<Box p={[0.2, 0.08, 0]} s={[1.4, 0.18, 0.5]} c="#b9c4d6" /></group>
    <group position={[1.0, 2.8, -1.1]}>{[0, 1, 2, 3].map((i) => <Ball key={i} p={[(i % 2) * 0.35 - 0.15, 0.3 + (i > 1 ? 0.25 : 0), 0]} s={0.3} c={["#57bb55", "#6cc95f", "#48ad4d", "#7ed46c"][i]} />)}</group>
    {/* door */}
    <group position={[-1.8, 2.1, 0.05]} rotation={[0, -open * 1.95, 0]}>
      <Box p={[1.8, 0, 0]} s={[3.62, 6.7, 0.24]} c="#f7fbff" r={0.1} rough={0.35} />
      <Box p={[3.3, 0.2, 0.22]} s={[0.12, 1.9, 0.14]} c="#aab6c8" metal={0.4} rough={0.3} />
      <Box p={[1.3, 0.3, 0.14]} s={[0.9, 1.0, 0.03]} c="#fff3b0" r={0.01} rot={[0, 0, 0.06]} />
      <Ball p={[1.3, 0.75, 0.18]} s={0.1} c="#e23b52" />
      <Box p={[2.2, -0.3, 0.14]} s={[0.75, 0.75, 0.03]} c="#b8ecd9" r={0.01} rot={[0, 0, -0.08]} />
      <Ball p={[2.2, 0.0, 0.18]} s={0.09} c="#2f9fe0" />
      <Ball p={[2.0, 1.2, 0.18]} s={0.12} c="#57bb55" />
      <Ball p={[2.5, 1.0, 0.18]} s={0.1} c="#ffd23c" />
    </group>
  </group>
);

export const Stage: React.FC<{ t: number }> = ({ t }) => {
  const n1 = useMemo(() => textTex("1", "#ffd23c", "#141a2b", 360, 360, 250), []);
  const n2 = useMemo(() => textTex("2", "#e7edf6", "#141a2b", 360, 360, 250), []);
  return (
    <group>
      <Plane p={[0, 0, 0]} w={30} h={16} rot={[-Math.PI / 2, 0, 0]} c="#7a5ad0" />
      {Array.from({ length: 23 }, (_, i) => <Cyl key={i} p={[(i - 11) * 0.72, 4, -4 + 0.12 * (i % 2)]} a={0.42} h={9} c={i % 2 ? "#5a3fb0" : "#6a4cc4"} rough={0.95} seg={20} />)}
      {[-1, 1].map((q) => (
        <mesh key={q} position={[q * 1.9 + 0.25 * Math.sin(t * 1.6 + q), 4, -2.6]} rotation={[0, 0, -q * 0.4]}>
          <coneGeometry args={[1.25, 8, 40, 1, true]} />
          <meshBasicMaterial color="#fff2c0" transparent opacity={0.13} depthWrite={false} side={THREE.DoubleSide} />
        </mesh>
      ))}
      <Box p={[-0.88, 0.8, 0]} s={[1.7, 1.6, 1.5]} c="#dcd8ee" />
      <Box p={[0.88, 0.45, 0]} s={[1.7, 0.9, 1.5]} c="#dcd8ee" />
      <Plane p={[-0.88, 0.85, 0.76]} w={0.95} h={0.95} map={n1} />
      <Plane p={[0.88, 0.45, 0.76]} w={0.68} h={0.68} map={n2} />
      <Box p={[0, 0.05, 0.1]} s={[4.4, 0.14, 2.4]} c="#ffcf5a" />
      {Array.from({ length: 9 }, (_, i) => <Ball key={i} p={[(i - 4) * 0.52, 0.06, 1.35]} s={0.085} c="#fff6c8" glow="#ffdf7a" gi={0.6 + 0.5 * Math.sin(t * 10 + i * 2.1)} shadow={false} />)}
    </group>
  );
};

export const Palace: React.FC<{ t: number }> = ({ t }) => (
  <group>
    <Plane p={[0, 2, -5]} w={26} h={14} c="#b8304a" />
    {[-8, -4, 0, 4, 8].map((x) => (
      <group key={x} position={[x, 1.7, -4.85]}>
        <Box s={[2.7, 4.6, 0.14]} c="#ffcf5a" metal={0.3} rough={0.4} r={0.12} />
        <Box p={[0, 0, 0.05]} s={[2.4, 4.3, 0.12]} c="#cf4460" r={0.1} />
        <Ball p={[0, 1.2, 0.1]} s={[0.4, 0.5, 0.06]} c="#ffcf5a" metal={0.3} rough={0.4} shadow={false} />
        {[-1, 1].map((q) => <Ball key={q} p={[q * 0.55, 1.0, 0.1]} s={[0.35, 0.16, 0.05]} rot={[0, 0, q * 0.5]} c="#ffcf5a" metal={0.3} rough={0.4} shadow={false} />)}
      </group>
    ))}
    {[-6, -2, 2, 6].map((x) => <group key={x}><Cyl p={[x, 1.5, -4.4]} a={0.3} h={7} c="#fff3e0" /><Cyl p={[x, 4.3, -4.4]} a={0.48} b={0.34} h={0.35} c="#ffcf5a" metal={0.3} rough={0.4} /></group>)}
    <Table w={18} d={2.5} c="#e8d9c2" trim="#e0a52e" z={0.5} />
    {[-6.2, -2.1, 2.1, 6.2].map((x) => <Candle key={x} p={[x, 0, 0]} t={t} />)}
  </group>
);

export const Cafeteria: React.FC = () => {
  const tile = useTex(512, 512, (c) => {
    c.fillStyle = "#ffffff";
    c.fillRect(0, 0, 512, 512);
    for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) {
      c.fillStyle = (i * 3 + j) % 5 === 0 ? "#f5d27a" : "#c9e4ec";
      c.beginPath();
      c.roundRect(i * 128 + 4, j * 128 + 4, 120, 120, 10);
      c.fill();
    }
  }, [6, 4]);
  return (
    <group>
      <Plane p={[0, 2.5, -7]} w={24} h={16} map={tile} />
      {[-3.2, 0.6, 4.4].map((x) => (
        <group key={x} position={[x, 3.7, -6.9]}>
          <Box s={[2.9, 2.5, 0.16]} c="#ffffff" />
          <Box p={[0, 0, 0.05]} s={[2.6, 2.2, 0.14]} c="#9fdcf5" glow="#a8e4ff" gi={0.35} />
          <Ball p={[0.5, 0.3, 0.13]} s={[0.5, 0.22, 0.03]} c="#fff" glow="#fff" gi={0.5} shadow={false} />
          <Box p={[0, 0, 0.14]} s={[0.1, 2.2, 0.08]} c="#ffffff" />
        </group>
      ))}
      <Box p={[0, 1.0, -6.3]} s={[14, 1.4, 1.2]} c="#ff8a5c" />
      <Box p={[0, 1.75, -6.2]} s={[14.2, 0.14, 1.5]} c="#dfe6ee" />
      {[-2, -0.7, 0.9, 2.3].map((x, i) => <group key={x}><Cyl p={[x, 1.95, -6]} a={0.4} h={0.3} c="#c9d3de" metal={0.4} rough={0.3} /><Ball p={[x, 2.1, -6]} s={[0.36, 0.18, 0.36]} c={["#ffd23c", "#ef7d57", "#7ccc62", "#f3e2c4"][i]} /></group>)}
      {[-3.6, 3.6].map((x) => <group key={x} position={[x, 0, -3.4]}><Box p={[0, -0.3, 0]} s={[3.4, 0.16, 1.5]} c="#5fb7e6" /><Box p={[0, -1.3, 0]} s={[0.2, 2, 0.6]} c="#c9d3de" /></group>)}
      <Box p={[0, -0.14, 0.2]} s={[12, 0.22, 3.6]} c="#6cc3ee" r={0.09} />
      <Box p={[0, -0.27, 2.0]} s={[12, 0.2, 0.08]} c="#4a9fd0" r={0.03} />
      {/* tray */}
      <Box p={[0, 0.03, 0.15]} s={[3.5, 0.12, 2.3]} c="#ff6f61" r={0.06} />
      <Box p={[0, 0.07, 0.15]} s={[3.25, 0.1, 2.05]} c="#ff8a7c" r={0.05} />
    </group>
  );
};
/** lathe glass vase, base at y=0, rim at 1.5 */
export const Vase: React.FC = () => {
  const g = useMemo(() => new THREE.LatheGeometry(new THREE.SplineCurve(([[0.5, 0], [0.48, 0.05], [0.14, 0.14], [0.12, 0.28], [0.4, 0.42], [0.62, 0.75], [0.64, 1.1], [0.7, 1.42], [0.78, 1.55]] as [number, number][]).map((q) => new THREE.Vector2(...q))).getPoints(48), 56), []);
  return (
    <group>
      <mesh geometry={g} renderOrder={5}>
        <meshStandardMaterial color="#d6f4ff" transparent opacity={0.36} roughness={0.04} metalness={0.25} side={THREE.DoubleSide} depthWrite={false} />
      </mesh>
      <mesh rotation={[Math.PI / 2, 0, 0]} position={[0, 1.55, 0]}><torusGeometry args={[0.78, 0.028, 10, 60]} /><Mat c="#ffffff" rough={0.05} /></mesh>
      <mesh rotation={[Math.PI / 2, 0, 0]} position={[0, 0.03, 0]}><torusGeometry args={[0.5, 0.03, 10, 60]} /><Mat c="#ffffff" rough={0.05} /></mesh>
      {Array.from({ length: 12 }, (_, i) => {
        const a = (i / 12) * Math.PI * 2;
        return <Limb key={i} a={[Math.sin(a) * 0.5, 0.52, Math.cos(a) * 0.5]} b={[Math.sin(a) * 0.645, 1.0, Math.cos(a) * 0.645]} r={0.016} c="#ffffff" rough={0.05} op={0.7} />;
      })}
    </group>
  );
};
export const Coin: React.FC<{ p: V3; rot?: V3; s?: number }> = ({ p, rot = [0, 0, 0], s = 1 }) => (
  <group position={p} rotation={rot} scale={s}>
    <Cyl a={0.3} h={0.1} c="#ffc42e" metal={0.5} rough={0.28} glow="#ffae1a" gi={0.18} />
    <Cyl a={0.22} h={0.12} c="#ffdc6a" metal={0.5} rough={0.28} glow="#ffae1a" gi={0.18} />
  </group>
);
export const Fly: React.FC<{ t: number; i: number; c: V3 }> = ({ t, i, c }) => {
  const a = t * (5 + i) + i * 2.1;
  return (
    <group position={[c[0] + Math.sin(a) * (1.1 + 0.15 * i), c[1] + 0.35 * Math.sin(a * 1.7 + i), c[2] + Math.cos(a) * 0.7]}>
      <Ball s={[0.07, 0.06, 0.06]} c="#2a2d3a" />
      {[-1, 1].map((q) => <Ball key={q} p={[q * 0.05, 0.07, 0]} s={[0.075, 0.03, 0.05]} rot={[0, 0, q * (0.4 + 0.5 * Math.sin(t * 70))]} c="#e6f3ff" shadow={false} />)}
    </group>
  );
};
export { k };
