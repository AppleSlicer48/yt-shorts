import { useLayoutEffect, useMemo, useRef } from "react";
import { Easing, interpolate } from "remotion";
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";

export type V3 = [number, number, number];
export const io = Easing.inOut(Easing.cubic);
export const out = Easing.out(Easing.cubic);
export const inn = Easing.in(Easing.quad);
export const back = Easing.out(Easing.back(1.8));
export const k = (t: number, a: number[], b: number[], e: (n: number) => number = io) =>
  interpolate(t, a, b, { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: e });
/** decaying wiggle that starts at t0 */
export const wig = (t: number, t0: number, amp: number, f = 22, d = 6) => (t < t0 ? 0 : amp * Math.sin((t - t0) * f) * Math.exp(-(t - t0) * d));
/** hop from a to b: 0..1 progress and height */
export const hop = (t: number, a: number, b: number, h: number) => {
  const u = Math.min(1, Math.max(0, (t - a) / (b - a)));
  return { u, y: 4 * h * u * (1 - u) };
};
/** pop-in scale */
export const pop = (t: number, t0: number, d = 0.28) => k(t, [t0, t0 + d], [0.001, 1], back);
export const mixc = (a: string, b: string, u: number) => "#" + new THREE.Color(a).lerp(new THREE.Color(b), Math.min(1, Math.max(0, u))).getHexString();

export const canvasTexture = (w: number, h: number, draw: (c: CanvasRenderingContext2D) => void, rep?: [number, number]) => {
  const el = document.createElement("canvas");
  el.width = w;
  el.height = h;
  draw(el.getContext("2d") as CanvasRenderingContext2D);
  const tex = new THREE.CanvasTexture(el);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  if (rep) tex.repeat.set(...rep);
  tex.anisotropy = 8;
  return tex;
};

type MatP = { c: string; rough?: number; metal?: number; glow?: string; gi?: number; map?: THREE.Texture; op?: number };
export const Mat: React.FC<MatP> = ({ c, rough = 0.7, metal = 0, glow, gi = 1, map, op }) => (
  <meshStandardMaterial color={c} roughness={rough} metalness={metal} map={map ?? null} emissive={glow ?? "#000000"} emissiveIntensity={glow ? gi : 0} transparent={op !== undefined} opacity={op ?? 1} depthWrite={op === undefined} />
);
type Bx = { p?: V3; s: V3; r?: number; rot?: V3; shadow?: boolean } & MatP;
export const Box: React.FC<Bx> = ({ p = [0, 0, 0], s, r = 0.06, rot = [0, 0, 0], shadow = true, ...m }) => {
  const g = useMemo(() => new RoundedBoxGeometry(s[0], s[1], s[2], 4, Math.min(r, s[0] / 2.01, s[1] / 2.01, s[2] / 2.01)), [s[0], s[1], s[2], r]);
  return (
    <mesh geometry={g} position={p} rotation={rot} castShadow={shadow} receiveShadow>
      <Mat {...m} />
    </mesh>
  );
};
export const Ball: React.FC<{ p?: V3; s: number | V3; rot?: V3; shadow?: boolean } & MatP> = ({ p = [0, 0, 0], s, rot = [0, 0, 0], shadow = true, ...m }) => (
  <mesh position={p} scale={s} rotation={rot} castShadow={shadow} receiveShadow>
    <sphereGeometry args={[1, 32, 22]} />
    <Mat {...m} />
  </mesh>
);
export const Cyl: React.FC<{ p?: V3; a: number; b?: number; h: number; rot?: V3; seg?: number } & MatP> = ({ p = [0, 0, 0], a, b, h, rot = [0, 0, 0], seg = 40, ...m }) => (
  <mesh position={p} rotation={rot} castShadow receiveShadow>
    <cylinderGeometry args={[a, b ?? a, h, seg]} />
    <Mat {...m} />
  </mesh>
);
export const Limb: React.FC<{ a: V3; b: V3; r: number } & MatP> = ({ a, b, r, ...m }) => {
  const A = new THREE.Vector3(...a);
  const B = new THREE.Vector3(...b);
  const d = B.clone().sub(A);
  const len = Math.max(0.001, d.length());
  const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize());
  return (
    <group position={A.add(B).multiplyScalar(0.5)} quaternion={q}>
      <mesh scale={[r, len / 2, r]} castShadow>
        <cylinderGeometry args={[1, 1, 2, 20]} />
        <Mat {...m} />
      </mesh>
      <Ball p={[0, -len / 2, 0]} s={r} {...m} />
      <Ball p={[0, len / 2, 0]} s={r} {...m} />
    </group>
  );
};
export const Lathe: React.FC<{ pts: [number, number][]; p?: V3; side?: THREE.Side } & MatP> = ({ pts, p = [0, 0, 0], side = THREE.DoubleSide, ...m }) => {
  const key = JSON.stringify(pts);
  const g = useMemo(() => new THREE.LatheGeometry(new THREE.SplineCurve(pts.map((q) => new THREE.Vector2(...q))).getPoints(40), 48), [key]);
  return (
    <mesh geometry={g} position={p} castShadow receiveShadow>
      <meshStandardMaterial color={m.c} roughness={m.rough ?? 0.7} metalness={m.metal ?? 0} side={side} />
    </mesh>
  );
};

export type Mouth = "smile" | "grin" | "o" | "flat" | "sad" | "eek" | "smirk";
export type Mood = { m: Mouth; x?: number; y?: number; lid?: number; brow?: number };
export const blink = (t: number, ts: number[]) => (ts.some((b) => t > b && t < b + 0.1) ? 1 : 0);
const INK = "#1b2030";
/** face drawn on a surface; surf(x,y) gives the z of the skin */
export const Face: React.FC<{ mood: Mood; s?: number; surf: (x: number, y: number) => number; gap?: number; cheeks?: string }> = ({ mood, s = 1, surf, gap = 0.25, cheeks }) => {
  const lid = mood.lid ?? 0;
  const lx = mood.x ?? 0;
  const ly = mood.y ?? 0;
  const my = -0.24;
  return (
    <group scale={s}>
      {[-1, 1].map((q) => (
        <group key={q} position={[q * gap, 0.12, surf(q * gap * s, 0.12 * s) / s]} rotation={[0, q * 0.12, 0]}>
          <mesh scale={[0.21, 0.245 * (1 - 0.9 * Math.min(1, lid)), 0.11]}>
            <sphereGeometry args={[1, 36, 24]} />
            <Mat c="#ffffff" rough={0.2} />
          </mesh>
          {lid < 0.95 ? (
            <group position={[lx * 0.075, ly * 0.085, 0.07]}>
              <mesh scale={[0.115, 0.135 * (1 - 0.6 * lid), 0.055]}>
                <sphereGeometry args={[1, 30, 20]} />
                <Mat c={INK} rough={0.15} />
              </mesh>
              <mesh position={[0.038, 0.05, 0.046]} scale={[0.037, 0.037, 0.02]}>
                <sphereGeometry args={[1, 14, 10]} />
                <meshBasicMaterial color="#ffffff" />
              </mesh>
            </group>
          ) : null}
          {mood.brow !== undefined ? (
            <mesh position={[0, 0.33 + Math.max(0, mood.brow) * 0.12, 0.05]} rotation={[0, 0, Math.PI / 2 + q * (mood.m === "smirk" ? mood.brow * 0.8 : mood.brow > 0 ? -mood.brow * 0.5 : mood.brow)]}>
              <capsuleGeometry args={[0.032, 0.2, 6, 12]} />
              <Mat c={INK} />
            </mesh>
          ) : null}
          {cheeks ? (
            <mesh position={[q * 0.17, -0.27, -0.02]} scale={[0.1, 0.065, 0.03]}>
              <sphereGeometry args={[1, 20, 14]} />
              <Mat c={cheeks} rough={0.9} />
            </mesh>
          ) : null}
        </group>
      ))}
      <group position={[0, my, surf(0, my * s) / s + 0.015]}>
        {mood.m === "smile" || mood.m === "smirk" ? (
          <mesh position={[mood.m === "smirk" ? 0.05 : 0, 0.07, 0.01]} rotation={[0, 0, Math.PI * (mood.m === "smirk" ? 1.25 : 1.17)]}>
            <torusGeometry args={[0.16, 0.028, 12, 36, Math.PI * 0.66]} />
            <Mat c={INK} rough={0.4} />
          </mesh>
        ) : null}
        {mood.m === "sad" ? (
          <mesh position={[0, -0.16, 0.01]} rotation={[0, 0, Math.PI * 0.17]}>
            <torusGeometry args={[0.15, 0.028, 12, 36, Math.PI * 0.66]} />
            <Mat c={INK} rough={0.4} />
          </mesh>
        ) : null}
        {mood.m === "flat" ? (
          <mesh position={[0, -0.04, 0.01]} rotation={[0, 0, Math.PI / 2]}>
            <capsuleGeometry args={[0.028, 0.2, 8, 12]} />
            <Mat c={INK} rough={0.4} />
          </mesh>
        ) : null}
        {mood.m === "o" ? (
          <mesh position={[0, -0.05, 0]} scale={[0.105, 0.14, 0.035]}>
            <sphereGeometry args={[1, 28, 18]} />
            <Mat c={INK} rough={0.4} />
          </mesh>
        ) : null}
        {mood.m === "eek" ? (
          <group position={[0, -0.03, 0.01]}>
            <Box s={[0.42, 0.2, 0.05]} r={0.09} c={INK} shadow={false} />
            <Box p={[0, 0, 0.02]} s={[0.35, 0.13, 0.04]} r={0.05} c="#ffffff" shadow={false} />
            {[-0.085, 0, 0.085].map((x) => (
              <Box key={x} p={[x, 0, 0.03]} s={[0.014, 0.13, 0.03]} r={0.005} c={INK} shadow={false} />
            ))}
            <Box p={[0, 0, 0.03]} s={[0.35, 0.014, 0.03]} r={0.005} c={INK} shadow={false} />
          </group>
        ) : null}
        {mood.m === "grin" ? (
          <group position={[0, 0.06, 0.03]}>
            <mesh rotation={[0, 0, Math.PI]}>
              <circleGeometry args={[0.21, 40, 0, Math.PI]} />
              <Mat c={INK} rough={0.5} />
            </mesh>
            <mesh position={[0, -0.125, 0.004]} scale={[1, 0.65, 1]}>
              <circleGeometry args={[0.1, 32]} />
              <Mat c="#ff7d86" />
            </mesh>
            <mesh position={[0, -0.028, 0.006]}>
              <planeGeometry args={[0.36, 0.052]} />
              <Mat c="#ffffff" />
            </mesh>
          </group>
        ) : null}
      </group>
    </group>
  );
};

/* ---------- pineapple ---------- */
const PH = 2.1; // body height
const PR = 0.86; // body radius
const prof = (v: number) => PR * (1 - Math.abs(2 * v - 1) ** 2.7) ** 0.5 * (1.04 - 0.1 * v); // v 0..1
const leafGeo = (len: number, w: number, bend: number) => {
  const g = new THREE.ConeGeometry(w, len, 10, 12);
  g.translate(0, len / 2, 0);
  const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const y = p.getY(i);
    const u = y / len;
    const fat = Math.sin(Math.PI * Math.min(1, 0.28 + u * 0.72)) / Math.max(0.08, 1 - u) * 0.75;
    p.setXYZ(i, p.getX(i) * Math.min(fat, 3), y * (1 - 0.18 * bend * u), p.getZ(i) * 0.35 + bend * len * 0.55 * u * u);
  }
  g.computeVertexNormals();
  return g;
};
export const pineSurf = (x: number, y: number) => {
  const v = (y + PFACE) / PH;
  const r = prof(Math.min(0.98, Math.max(0.02, v)));
  return Math.sqrt(Math.max(0.01, r * r - x * x));
};
export const PFACE = 1.22;
type PineP = { mood: Mood; brown?: number; cold?: number; droop?: number; hands?: [V3, V3]; bow?: boolean; sway?: number; s?: number };
export const Pineapple: React.FC<PineP> = ({ mood, brown = 0, cold = 0, droop = 0, hands, bow = true, sway = 0, s = 1 }) => {
  const studs = useRef<THREE.InstancedMesh>(null);
  const tips = useRef<THREE.InstancedMesh>(null);
  const d = useMemo(() => {
    const body = new THREE.LatheGeometry(Array.from({ length: 41 }, (_, i) => new THREE.Vector2(Math.max(0.001, prof(i / 40)), (i / 40) * PH)), 56);
    const M: THREE.Matrix4[] = [];
    const T: THREE.Matrix4[] = [];
    const rows = 11;
    for (let r = 0; r < rows; r++) {
      const v = 0.07 + (r / (rows - 1)) * 0.86;
      const R = prof(v);
      const n = 14;
      for (let i = 0; i < n; i++) {
        const a = ((i + (r % 2) / 2) / n) * Math.PI * 2;
        const x = Math.sin(a) * R;
        const z = Math.cos(a) * R;
        const y = v * PH;
        if (z > 0 && Math.abs(x) < 0.5 && y > PFACE - 0.44 && y < PFACE + 0.42) continue;
        const e = 0.01;
        const slope = (prof(Math.min(0.99, v + e)) - prof(Math.max(0.01, v - e))) / (2 * e * PH);
        const nrm = new THREE.Vector3(Math.sin(a), -slope, Math.cos(a)).normalize();
        const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 0, 1), nrm);
        const w = ((2 * Math.PI * R) / n) * 0.5;
        const h = (PH * 0.86) / (rows - 1);
        const base = new THREE.Matrix4().compose(new THREE.Vector3(x, y, z).addScaledVector(nrm, -0.02), q, new THREE.Vector3(Math.max(0.05, w), h * 0.98, 0.15));
        M.push(base);
        T.push(new THREE.Matrix4().compose(new THREE.Vector3(x, y, z).addScaledVector(nrm, 0.105), q, new THREE.Vector3(0.022, 0.05, 0.03)));
      }
    }
    const stud = new THREE.ConeGeometry(1, 1, 4, 1);
    stud.rotateX(Math.PI / 2);
    stud.translate(0, 0, 0.5);
    return { body, M, T, stud, tip: new THREE.SphereGeometry(1, 8, 6), leaves: [leafGeo(1.0, 0.15, 1.0), leafGeo(1.25, 0.15, 0.55), leafGeo(1.35, 0.13, 0.18)] };
  }, []);
  useLayoutEffect(() => {
    d.M.forEach((m, i) => studs.current?.setMatrixAt(i, m));
    d.T.forEach((m, i) => tips.current?.setMatrixAt(i, m));
    if (studs.current) studs.current.instanceMatrix.needsUpdate = true;
    if (tips.current) tips.current.instanceMatrix.needsUpdate = true;
  }, [d]);
  const tint = (c: string) => (cold > 0 ? (cold < 0.45 ? mixc(c, "#b5e3b4", cold / 0.45) : mixc("#b5e3b4", "#8fc4ea", (cold - 0.45) / 0.45)) : mixc(c, "#7a4a1c", brown));
  const gr = (c: string) => mixc(mixc(c, "#8a7a3a", brown), "#9ad0d8", cold * 0.8);
  const rings: [number, number, number, string][] = [[0, 8, 0.2, "#2f9e4f"], [1, 7, 0.1, "#46b95f"], [2, 4, 0.0, "#6fd07a"]];
  return (
    <group scale={s}>
      <mesh geometry={d.body} castShadow receiveShadow>
        <Mat c={tint("#ffb52b")} rough={0.55} />
      </mesh>
      <instancedMesh ref={studs} args={[d.stud, undefined, d.M.length]} castShadow receiveShadow frustumCulled={false}>
        <meshStandardMaterial color={tint("#ffc02e")} roughness={0.5} flatShading />
      </instancedMesh>
      <instancedMesh ref={tips} args={[d.tip, undefined, d.T.length]} frustumCulled={false}>
        <meshStandardMaterial color={tint("#b9701a")} roughness={0.8} />
      </instancedMesh>
      <group position={[0, PH - 0.1, 0]} rotation={[0, 0, sway]}>
        {rings.flatMap(([g, n, y, c]) =>
          Array.from({ length: n }, (_, i) => (
            <group key={`${g}-${i}`} rotation={[0, ((i + g * 0.5) / n) * Math.PI * 2, 0]} position={[0, y * 0.5, 0]}>
              <mesh geometry={d.leaves[g]} position={[0, 0, 0.2 - g * 0.07]} rotation={[0.25 - g * 0.08 + droop * (1.15 - g * 0.15), 0, sway * 0.6]} castShadow>
                <Mat c={gr(c)} rough={0.5} />
              </mesh>
            </group>
          )),
        )}
      </group>
      <group position={[0, PFACE, 0]}>
        <Face mood={mood} surf={(x, y) => pineSurf(x, y) + 0.01} s={1.22} cheeks={mixc("#ff8d5c", "#7a4a1c", brown)} />
      </group>
      {bow ? (
        <group position={[0, 0.5, pineSurf(0, 0.5 - PFACE) + 0.12]}>
          {[-1, 1].map((q) => (
            <mesh key={q} position={[q * 0.2, 0, 0]} rotation={[0, 0, (q * Math.PI) / 2]} scale={[1, 1, 0.45]} castShadow>
              <coneGeometry args={[0.17, 0.34, 20]} />
              <Mat c="#e23b52" rough={0.5} />
            </mesh>
          ))}
          <Ball s={[0.08, 0.1, 0.08]} c="#b8213a" />
        </group>
      ) : null}
      {hands
        ? [-1, 1].map((q, i) => (
            <group key={q}>
              <Limb a={[q * 0.78, 0.95, 0.15]} b={hands[i]} r={0.075} c={tint("#e99a1c")} />
              <Ball p={hands[i]} s={0.15} c="#ffffff" rough={0.5} />
            </group>
          ))
        : null}
    </group>
  );
};

/* ---------- celery ---------- */
const stalkGeo = (h: number, w: number, bend: number) => {
  const sh = new THREE.Shape();
  sh.absarc(0, 0, w, Math.PI * 1.06, Math.PI * 1.94, false);
  sh.absarc(0, 0.06, w * 0.7, Math.PI * 1.9, Math.PI * 1.1, true);
  const g = new THREE.ExtrudeGeometry(sh, { depth: h, bevelEnabled: true, bevelSize: 0.02, bevelThickness: 0.02, bevelSegments: 2, steps: 14, curveSegments: 14 });
  g.rotateX(-Math.PI / 2); // extrude goes up, opening faces -z
  const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const u = p.getY(i) / h;
    const sc = 1 - 0.35 * u;
    p.setX(i, p.getX(i) * sc);
    p.setZ(i, p.getZ(i) * sc + bend * u * u * h);
  }
  g.computeVertexNormals();
  return g;
};
export const Celery: React.FC<{ mood: Mood; fan?: number; s?: number; hands?: [V3, V3] }> = ({ mood, fan = 1, s = 1, hands }) => {
  const g = useMemo(() => [stalkGeo(2.2, 0.36, 0.1), stalkGeo(2.0, 0.34, 0.2), stalkGeo(2.35, 0.34, 0.06)], []);
  const lf = useMemo(() => leafGeo(0.85, 0.2, 0.5), []);
  const ST = [0, 1, 2, 3, 4, 5, 6];
  return (
    <group scale={s}>
      <Lathe pts={[[0.001, 0], [0.42, 0.02], [0.5, 0.25], [0.46, 0.55], [0.42, 1.5], [0.001, 1.55]]} c="#cfe9a0" rough={0.5} />
      {ST.map((i) => {
        const a = (i / 7) * Math.PI * 2;
        return (
          <group key={i} rotation={[0, a, 0]}>
            <group position={[0, 0.05, 0.2]} rotation={[i === 0 ? 0.03 : 0.05 + 0.09 * fan, 0, 0]}>
              <mesh geometry={g[i % 3]} castShadow receiveShadow>
                <Mat c={["#a9d86a", "#bfe482", "#9bd05c"][i % 3]} rough={0.42} />
              </mesh>
              {[-0.9, -0.3, 0.3, 0.9].map((a2, j) => (
                <group key={`l${j}`} position={[a2 * 0.22, 2.35 + 0.16 * (j % 2), 0.16]} rotation={[0.35, 0, -a2 * (0.35 + 0.35 * fan)]}>
                  <mesh geometry={lf} castShadow>
                    <Mat c={["#4fb556", "#7bd468", "#62c45c", "#3fa54a"][j]} rough={0.6} />
                  </mesh>
                </group>
              ))}
              {[[0, 2.45, 0.12, 0.3], [-0.27, 2.25, 0.14, 0.22], [0.27, 2.28, 0.12, 0.23], [0.05, 2.75, 0.2, 0.22], [-0.15, 2.62, 0.25, 0.18]].map((b, j) => (
                <mesh key={j} position={[b[0] * fan, b[1], b[2] * fan]} scale={[b[3], b[3] * 1.05, b[3] * 0.62]} rotation={[0.3, j, j * 0.7]} castShadow>
                  <icosahedronGeometry args={[1, 1]} />
                  <meshStandardMaterial color={["#3fa54a", "#57bb55", "#359143", "#6cc95f", "#48ad4d"][j]} roughness={0.75} flatShading />
                </mesh>
              ))}
            </group>
          </group>
        );
      })}
      <group position={[0, 1.35, 0]}>
        <Ball p={[0, -0.03, 0.27]} s={[0.47, 0.52, 0.42]} c="#b6de74" rough={0.45} />
        <Face mood={mood} surf={(x, y) => 0.27 + 0.42 * Math.sqrt(Math.max(0.02, 1 - (x / 0.47) ** 2 - ((y + 0.03) / 0.52) ** 2))} s={0.84} gap={0.23} cheeks="#8fc24e" />
      </group>
      {hands
        ? [-1, 1].map((q, i) => (
            <group key={q}>
              <Limb a={[q * 0.42, 1.0, 0.25]} b={hands[i]} r={0.065} c="#9bd05c" />
              <Ball p={hands[i]} s={0.13} c="#ffffff" />
            </group>
          ))
        : null}
    </group>
  );
};

/* ---------- soda can ---------- */
export const Can: React.FC<{ mood: Mood; s?: number; hands?: [V3, V3] }> = ({ mood, s = 1, hands }) => {
  const wrap = useMemo(
    () =>
      canvasTexture(1024, 512, (c) => {
        c.fillStyle = "#19b5a5";
        c.fillRect(0, 0, 1024, 512);
        c.fillStyle = "#12998d";
        for (let i = 0; i < 2; i++) {
          c.beginPath();
          c.moveTo(i * 512, 512);
          c.bezierCurveTo(i * 512 + 130, 330, i * 512 + 260, 560, i * 512 + 512, 380);
          c.lineTo(i * 512 + 512, 512);
          c.fill();
        }
        for (let i = 0; i < 46; i++) {
          c.fillStyle = `rgba(255,255,255,${0.25 + (i % 4) * 0.12})`;
          c.beginPath();
          c.arc((i * 211) % 1024, (i * 97) % 512, 5 + (i % 5) * 3.5, 0, 7);
          c.fill();
        }
        c.fillStyle = "#ffd23c";
        c.fillRect(0, 0, 1024, 26);
        c.fillRect(0, 486, 1024, 26);
      }),
    [],
  );
  const R = 0.62;
  return (
    <group scale={s}>
      <Lathe pts={[[0.001, 0.05], [0.44, 0.0], [0.5, 0.06], [0.61, 0.22]]} c="#e4eaf0" metal={0.75} rough={0.25} />
      <mesh position={[0, 1.06, 0]} castShadow receiveShadow>
        <cylinderGeometry args={[R, R, 1.7, 56, 1, true]} />
        <meshStandardMaterial map={wrap} roughness={0.25} metalness={0.25} />
      </mesh>
      <Lathe pts={[[0.62, 1.9], [0.6, 1.95], [0.5, 2.12], [0.5, 2.18], [0.46, 2.18], [0.45, 2.1], [0.001, 2.1]]} c="#e4eaf0" metal={0.75} rough={0.25} />
      <Box p={[0, 2.14, 0.1]} s={[0.2, 0.04, 0.36]} r={0.02} c="#f6f9fc" metal={0.6} rough={0.25} />
      <group position={[0, 1.15, 0]}>
        <Face mood={mood} surf={(x) => Math.sqrt(Math.max(0.05, R * R - x * x)) + 0.01} s={1.05} cheeks="#ff8fa0" />
      </group>
      {hands
        ? [-1, 1].map((q, i) => (
            <group key={q}>
              <Limb a={[q * 0.6, 0.95, 0.1]} b={hands[i]} r={0.065} c="#dfe6ee" metal={0.4} rough={0.3} />
              <Ball p={hands[i]} s={0.14} c="#ffffff" />
            </group>
          ))
        : null}
    </group>
  );
};

/* ---------- metal bar with a face ---------- */
export const Bar: React.FC<{ mood: Mood; c: string; s?: number; hands?: [V3, V3]; glow?: number }> = ({ mood, c, s = 1, hands, glow = 0 }) => {
  const g = useMemo(() => {
    const b = new RoundedBoxGeometry(1.7, 1.25, 0.9, 6, 0.1);
    const p = b.attributes.position;
    for (let i = 0; i < p.count; i++) {
      const u = (p.getY(i) + 0.625) / 1.25;
      p.setX(i, p.getX(i) * (1 - 0.17 * u));
      p.setZ(i, p.getZ(i) * (1 - 0.17 * u));
    }
    b.computeVertexNormals();
    return b;
  }, []);
  return (
    <group scale={s}>
      <mesh geometry={g} position={[0, 0.625, 0]} castShadow receiveShadow>
        <Mat c={c} metal={0.55} rough={0.24} glow={c} gi={0.16 + glow} />
      </mesh>
      <group position={[0, 0.68, 0]}>
        <Face mood={mood} surf={(_x, y) => 0.45 * (1 - 0.17 * ((y + 0.68) / 1.25)) + 0.01} s={1.08} gap={0.28} cheeks="#ff9d7a" />
      </group>
      {hands
        ? [-1, 1].map((q, i) => (
            <group key={q}>
              <Limb a={[q * 0.78, 0.5, 0.1]} b={hands[i]} r={0.065} c={c} metal={0.4} rough={0.3} />
              <Ball p={hands[i]} s={0.14} c="#ffffff" />
            </group>
          ))
        : null}
    </group>
  );
};

/* ---------- people ---------- */
export type Hair = "wig" | "tall" | "bun" | "tophat" | "crown" | "curls";
export type Look = { coat: string; trim: string; skin: string; hair: Hair; hc?: string; dress?: boolean; stache?: boolean };
export const LOOKS: Record<string, Look> = {
  duke: { coat: "#3f6fd8", trim: "#ffd56b", skin: "#f6c6a2", hair: "wig", hc: "#f7f4ee" },
  lady: { coat: "#ee6fa3", trim: "#fff0f5", skin: "#c98a5f", hair: "tall", hc: "#f7f0ff", dress: true },
  lord: { coat: "#2f9f83", trim: "#ffe9a8", skin: "#8b5a3c", hair: "wig", hc: "#ece7dd" },
  countess: { coat: "#8d63d6", trim: "#f6e8ff", skin: "#fbd3b6", hair: "tall", hc: "#ffe3c2", dress: true },
  gent: { coat: "#3b4560", trim: "#e86a5b", skin: "#f3c19b", hair: "tophat", hc: "#5a3a26", stache: true },
  miss: { coat: "#e3a22e", trim: "#fff6dc", skin: "#a96d47", hair: "bun", hc: "#33221b", dress: true },
  emperor: { coat: "#27408f", trim: "#ffcf4a", skin: "#f5c7a4", hair: "crown", hc: "#8a5a30", stache: true },
  grump: { coat: "#c4533f", trim: "#ffe0c0", skin: "#f2bd98", hair: "curls", hc: "#b9652f" },
  grump2: { coat: "#4c8f5a", trim: "#eaffd9", skin: "#7d4f35", hair: "bun", hc: "#1f1714", dress: true },
};
export const Person: React.FC<{ look: Look; mood: Mood; hands: [V3, V3]; lean?: number; nod?: number; children?: React.ReactNode }> = ({ look, mood, hands, lean = 0, nod = 0, children }) => {
  const { coat, trim, skin, hair, hc = "#fff", dress, stache } = look;
  const R = 0.56;
  return (
    <group rotation={[0, 0, lean]}>
      {dress ? (
        <>
          <Lathe pts={[[1.0, 0.0], [0.98, 0.18], [0.78, 0.75], [0.42, 1.25], [0.4, 1.5], [0.46, 1.75], [0.3, 1.95], [0.14, 2.0]]} c={coat} rough={0.65} />
          <Lathe pts={[[1.05, 0.0], [1.06, 0.1], [0.98, 0.2]]} c={trim} />
          <Cyl p={[0, 1.24, 0]} a={0.44} b={0.45} h={0.1} c={trim} />
        </>
      ) : (
        <>
          <Limb a={[-0.2, 0.15, 0]} b={[-0.18, 0.75, 0]} r={0.15} c={trim} />
          <Limb a={[0.2, 0.15, 0]} b={[0.18, 0.75, 0]} r={0.15} c={trim} />
          <Ball p={[-0.22, 0.1, 0.08]} s={[0.17, 0.1, 0.27]} c="#3a2a22" rough={0.3} />
          <Ball p={[0.22, 0.1, 0.08]} s={[0.17, 0.1, 0.27]} c="#3a2a22" rough={0.3} />
          <Lathe pts={[[0.56, 0.55], [0.52, 0.9], [0.46, 1.3], [0.48, 1.65], [0.34, 1.92], [0.14, 2.0]]} c={coat} rough={0.65} />
          {[0.85, 1.1, 1.35].map((y) => (
            <Ball key={y} p={[0, y, 0.5]} s={0.05} c="#ffd56b" metal={0.4} rough={0.3} />
          ))}
        </>
      )}
      <Ball p={[0, 1.86, 0.28]} s={[0.24, 0.18, 0.14]} c={trim} />
      {[-1, 1].map((q, i) => (
        <group key={q}>
          <Limb a={[q * 0.44, 1.68, 0]} b={[(q * 0.72 + hands[i][0]) / 2, (1.28 + hands[i][1]) / 2, hands[i][2] * 0.5]} r={0.13} c={coat} />
          <Limb a={[(q * 0.72 + hands[i][0]) / 2, (1.28 + hands[i][1]) / 2, hands[i][2] * 0.5]} b={hands[i]} r={0.115} c={coat} />
          <Ball p={hands[i]} s={0.16} c={skin} />
        </group>
      ))}
      <group position={[0, 2.5, 0]} rotation={[nod, 0, 0]}>
        <Ball s={[R, R * 1.04, R * 0.96]} c={skin} rough={0.6} />
        <Face mood={mood} surf={(x, y) => Math.sqrt(Math.max(0.02, R * R - x * x - y * y)) * 0.96} s={0.86} gap={0.25} cheeks="#f08d80" />
        <Ball p={[0, -0.06, R * 0.98]} s={[0.075, 0.07, 0.08]} c={mixc(skin, "#e07a60", 0.25)} />
        {[-1, 1].map((q) => (
          <Ball key={q} p={[q * R * 0.98, -0.02, 0]} s={[0.07, 0.12, 0.09]} c={skin} />
        ))}
        {stache
          ? [-1, 1].map((q) => (
              <mesh key={q} position={[q * 0.13, -0.15, R * 0.95]} rotation={[0, q * 0.35, q * 0.25]} scale={[1, 0.42, 0.5]}>
                <sphereGeometry args={[0.15, 20, 14]} />
                <Mat c={hc} />
              </mesh>
            ))
          : null}
        {hair === "crown" && stache ? (
          <>
            {[-1, 1].map((q) => <Limb key={q} a={[q * 0.2, -0.17, R * 0.9]} b={[q * 0.4, -0.08, R * 0.86]} r={0.035} c={hc} />)}
            <Ball p={[0, -0.52, R * 0.55]} s={[0.1, 0.17, 0.09]} c={hc} />
          </>
        ) : null}
        {hair === "wig" ? (
          <>
            <Ball p={[0, 0.27, -0.14]} s={[0.6, 0.47, 0.54]} c={hc} rough={0.9} />
            {[-1, 1].flatMap((q) => [0.08, -0.14, -0.36].map((y, j) => <Ball key={`${q}${j}`} p={[q * 0.6, y, -0.08]} s={[0.15, 0.13, 0.24]} c={hc} rough={0.9} />))}
          </>
        ) : null}
        {hair === "tall" ? (
          <>
            <Ball p={[0, 0.34, -0.14]} s={[0.58, 0.5, 0.52]} c={hc} rough={0.9} />
            <Ball p={[0, 0.78, -0.1]} s={[0.5, 0.45, 0.46]} c={hc} rough={0.9} />
            <Ball p={[0, 1.16, -0.06]} s={[0.36, 0.34, 0.34]} c={hc} rough={0.9} />
            {[-1, 1].flatMap((q) => [0.1, -0.16, -0.4].map((y, j) => <Ball key={`${q}${j}`} p={[q * 0.57, y, -0.05]} s={[0.12, 0.14, 0.14]} c={hc} rough={0.9} />))}
            <Ball p={[0.3, 0.85, 0.32]} s={0.11} c={coat} />
            <Ball p={[0.16, 0.95, 0.37]} s={0.08} c="#ffd56b" />
          </>
        ) : null}
        {hair === "bun" ? (
          <>
            <Ball p={[0, 0.22, -0.13]} s={[0.6, 0.48, 0.54]} c={hc} rough={0.8} />
            <Ball p={[0, 0.72, -0.15]} s={[0.27, 0.25, 0.27]} c={hc} rough={0.8} />
          </>
        ) : null}
        {hair === "curls" ? [-0.42, -0.2, 0.05, 0.28, 0.46].map((x, j) => <Ball key={j} p={[x, 0.4 - Math.abs(x) * 0.45, -0.05]} s={0.27} c={hc} rough={0.85} />) : null}
        {hair === "tophat" ? (
          <>
            <Ball p={[0, 0.16, -0.14]} s={[0.59, 0.42, 0.52]} c={hc} />
            <Cyl p={[0, 0.43, -0.02]} a={0.72} h={0.06} c="#262c3f" rough={0.4} />
            <Cyl p={[0, 0.8, -0.02]} a={0.46} b={0.42} h={0.74} c="#262c3f" rough={0.4} />
            <Cyl p={[0, 0.53, -0.02]} a={0.435} h={0.14} c={trim} />
          </>
        ) : null}
        {hair === "crown" ? (
          <>
            <Ball p={[0, 0.16, -0.14]} s={[0.59, 0.42, 0.52]} c={hc} />
            <group position={[0, 0.42, -0.02]}>
              <Crown s={0.62} />
            </group>
          </>
        ) : null}
      </group>
      {children}
    </group>
  );
};
export const Crown: React.FC<{ s?: number }> = ({ s = 1 }) => {
  const g = useMemo(() => {
    const n = 80;
    const pos: number[] = [];
    const idx: number[] = [];
    for (let i = 0; i <= n; i++) {
      const a = (i / n) * Math.PI * 2;
      const u = ((i / n) * 7) % 1;
      const h = 0.34 + 0.36 * (1 - Math.abs(2 * u - 1));
      for (const [r, y] of [[0.8, 0], [0.8 + 0.12 * h, h]]) pos.push(Math.sin(a) * r, y, Math.cos(a) * r);
      if (i < n) idx.push(i * 2, i * 2 + 2, i * 2 + 1, i * 2 + 1, i * 2 + 2, i * 2 + 3);
    }
    const b = new THREE.BufferGeometry();
    b.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
    b.setIndex(idx);
    b.computeVertexNormals();
    return b;
  }, []);
  return (
    <group scale={s}>
      <mesh geometry={g} castShadow>
        <meshStandardMaterial color="#ffc93a" metalness={0.45} roughness={0.25} side={THREE.DoubleSide} emissive="#ffae1a" emissiveIntensity={0.22} />
      </mesh>
      <mesh rotation={[Math.PI / 2, 0, 0]} position={[0, 0.06, 0]}>
        <torusGeometry args={[0.81, 0.07, 12, 48]} />
        <Mat c="#ffd86a" metal={0.4} rough={0.25} glow="#ffae1a" gi={0.2} />
      </mesh>
      {Array.from({ length: 7 }, (_, i) => {
        const a = ((i + 0.5) / 7) * Math.PI * 2;
        return (
          <group key={i}>
            <Ball p={[Math.sin(a) * 0.89, 0.74, Math.cos(a) * 0.89]} s={0.08} c="#fff3c4" rough={0.2} />
            <Ball p={[Math.sin(a) * 0.86, 0.2, Math.cos(a) * 0.86]} s={0.07} c={["#e23b52", "#2f9fe0"][i % 2]} rough={0.15} />
          </group>
        );
      })}
    </group>
  );
};
export const Fork: React.FC<{ c: string; s?: number; knife?: boolean; metal?: number }> = ({ c, s = 1, knife, metal = 0.55 }) => (
  <group scale={s}>
    <Limb a={[0, -0.95, 0]} b={[0, 0.3, 0]} r={0.06} c={c} metal={metal} rough={0.22} glow={c} gi={0.15} />
    <Ball p={[0, -0.95, 0]} s={[0.1, 0.16, 0.06]} c={c} metal={metal} rough={0.22} glow={c} gi={0.15} />
    {knife ? (
      <Box p={[0.05, 0.75, 0]} s={[0.24, 1.0, 0.05]} r={0.11} c={c} metal={metal} rough={0.2} glow={c} gi={0.15} />
    ) : (
      <>
        <Box p={[0, 0.42, 0]} s={[0.42, 0.26, 0.08]} r={0.1} c={c} metal={metal} rough={0.22} glow={c} gi={0.15} />
        {[-0.165, -0.055, 0.055, 0.165].map((x) => (
          <Limb key={x} a={[x, 0.5, 0]} b={[x, 1.02, 0]} r={0.033} c={c} metal={metal} rough={0.22} glow={c} gi={0.15} />
        ))}
      </>
    )}
  </group>
);
/** four-point sparkle that always faces the camera (+z) */
export const Spark: React.FC<{ p: V3; s: number; rot?: number; c?: string }> = ({ p, s, rot = 0, c = "#ffffff" }) => {
  const g = useMemo(() => {
    const sh = new THREE.Shape();
    for (let i = 0; i < 8; i++) {
      const r = i % 2 ? 0.17 : 1;
      const a = (i / 8) * Math.PI * 2;
      if (i) sh.lineTo(Math.sin(a) * r, Math.cos(a) * r);
      else sh.moveTo(0, r);
    }
    return new THREE.ShapeGeometry(sh);
  }, []);
  return s > 0.01 ? (
    <mesh geometry={g} position={p} scale={s} rotation={[0, 0, rot]}>
      <meshBasicMaterial color={c} side={THREE.DoubleSide} />
    </mesh>
  ) : null;
};
export const Burst: React.FC<{ t: number; t0: number; p: V3; n?: number; r?: number; c?: string[]; d?: number }> = ({ t, t0, p, n = 10, r = 1.6, c = ["#ffffff", "#ffe27a"], d = 0.6 }) => {
  if (t < t0 || t > t0 + d) return null;
  const u = (t - t0) / d;
  return (
    <>
      {Array.from({ length: n }, (_, i) => {
        const a = (i / n) * Math.PI * 2 + 0.3;
        const q = (1 - (1 - u) ** 3) * r * (0.75 + 0.25 * ((i * 7) % 4) / 3);
        return <Spark key={i} p={[p[0] + Math.sin(a) * q, p[1] + Math.cos(a) * q, p[2]]} s={0.24 * Math.sin(Math.PI * Math.min(1, 0.2 + 0.8 * u))} rot={u * 2 + i} c={c[i % c.length]} />;
      })}
    </>
  );
};
