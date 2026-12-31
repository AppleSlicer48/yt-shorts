import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { useLayoutEffect, useMemo } from "react";
import { random, useCurrentFrame, useVideoConfig } from "remotion";
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { cameraAt, HITS, HOLE, LID, lidPose, type Mood, moodAt, shotAt, THICK, warp } from "./motion";

const canvasTexture = (w: number, h: number, draw: (c: CanvasRenderingContext2D) => void, rep?: [number, number]) => {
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
const roundRect = (s: number, r: number) => {
  const p = new THREE.Shape();
  p.moveTo(-s + r, -s);
  p.lineTo(s - r, -s);
  p.absarc(s - r, -s + r, r, -Math.PI / 2, 0, false);
  p.lineTo(s, s - r);
  p.absarc(s - r, s - r, r, 0, Math.PI / 2, false);
  p.lineTo(-s + r, s);
  p.absarc(-s + r, s - r, r, Math.PI / 2, Math.PI, false);
  p.lineTo(-s, -s + r);
  p.absarc(-s + r, -s + r, r, Math.PI, Math.PI * 1.5, false);
  return p;
};
const outline = (round: boolean, s: number, r = 0.05) => {
  if (!round) return roundRect(s, r);
  const p = new THREE.Shape();
  p.absarc(0, 0, s, 0, Math.PI * 2, false);
  return p;
};
const ring = (round: boolean, a: number, b: number, h: number, bevel = 0) => {
  const sh = outline(round, a - bevel, round ? 0 : 0.12);
  sh.holes.push(outline(round, b + bevel));
  const g = new THREE.ExtrudeGeometry(sh, {
    depth: h - 2 * bevel,
    bevelEnabled: bevel > 0,
    bevelSize: bevel,
    bevelThickness: bevel,
    bevelSegments: 3,
    curveSegments: 72,
  });
  g.rotateX(-Math.PI / 2);
  g.translate(0, bevel, 0);
  return g;
};

const Street: React.FC<{ round: boolean }> = ({ round }) => {
  const g = useMemo(() => {
    const ground = new THREE.Shape();
    ground.moveTo(-30, -14);
    ground.lineTo(30, -14);
    ground.lineTo(30, 4.4);
    ground.lineTo(-30, 4.4);
    ground.holes.push(outline(round, LID + 0.32, 0.12));
    const gg = new THREE.ShapeGeometry(ground, 72);
    gg.rotateX(-Math.PI / 2);
    const s = HOLE;
    const shaft = round ? new THREE.CylinderGeometry(s, s, 7, 72, 1, true) : new THREE.BoxGeometry(2 * s, 7, 2 * s);
    return {
      ground: gg,
      collar: ring(round, LID + 0.34, LID + 0.025, 0.21, 0.025),
      ledge: ring(round, LID + 0.2, HOLE, 0.08),
      shaft,
    };
  }, [round]);
  const asphalt = useMemo(
    () =>
      canvasTexture(
        512,
        512,
        (c) => {
          c.fillStyle = "#5b6577";
          c.fillRect(0, 0, 512, 512);
          for (let i = 0; i < 2600; i++) {
            const v = random(`v${i}`);
            c.fillStyle = v > 0.5 ? `rgba(255,255,255,${0.05 + 0.07 * v})` : `rgba(20,25,40,${0.06 + 0.12 * v})`;
            c.beginPath();
            c.arc(random(`x${i}`) * 512, random(`y${i}`) * 512, 0.7 + 1.6 * random(`r${i}`), 0, 7);
            c.fill();
          }
        },
        [0.28, 0.28],
      ),
    [],
  );
  const brick = useMemo(
    () =>
      canvasTexture(
        1024,
        1024,
        (c) => {
          c.fillStyle = "#8d7468";
          c.fillRect(0, 0, 1024, 1024);
          for (let r = 0; r < 16; r++)
            for (let q = -1; q < 9; q++) {
              const v = random(`b${r}-${(q + 9) % 8}`);
              c.fillStyle = `hsl(${14 + v * 8},${38 + v * 12}%,${46 + v * 12}%)`;
              c.beginPath();
              c.roundRect(q * 128 + (r % 2) * 64 + 4, r * 64 + 4, 120, 56, 8);
              c.fill();
            }
          const gr = c.createLinearGradient(0, 0, 0, 1024);
          gr.addColorStop(0, "rgba(8,10,20,0)");
          gr.addColorStop(0.12, "rgba(8,10,20,.25)");
          gr.addColorStop(0.45, "rgba(8,10,20,.93)");
          gr.addColorStop(1, "rgba(8,10,20,1)");
          c.fillStyle = gr;
          c.fillRect(0, 0, 1024, 1024);
        },
        round ? [2, 1] : [1, 1],
      ),
    [round],
  );
  return (
    <group>
      <mesh geometry={g.ground} receiveShadow>
        <meshStandardMaterial map={asphalt} roughness={0.95} />
      </mesh>
      <mesh geometry={g.collar} position={[0, -0.19, 0]} receiveShadow castShadow>
        <meshStandardMaterial color="#bcc4ce" roughness={0.75} />
      </mesh>
      <mesh geometry={g.ledge} position={[0, -0.25, 0]} receiveShadow>
        <meshStandardMaterial color="#a9b2bd" roughness={0.8} />
      </mesh>
      <mesh geometry={g.shaft} position={[0, -3.7, 0]}>
        <meshStandardMaterial map={brick} side={THREE.BackSide} roughness={1} />
      </mesh>
      <mesh position={[0, -7, 0]} rotation={[-Math.PI / 2, 0, 0]}>
        <planeGeometry args={[4, 4]} />
        <meshBasicMaterial color="#05060d" />
      </mesh>
      {[0, 1, 2, 3, 4].map((i) => (
        <mesh key={i} position={[0, -0.62 - i * 0.42, -HOLE + 0.12]} rotation={[0, 0, Math.PI / 2]}>
          <capsuleGeometry args={[0.035, 0.62, 6, 12]} />
          <meshStandardMaterial color={["#e7edf3", "#b4bcc8", "#6b7280", "#343a46", "#151821"][i]} roughness={0.5} />
        </mesh>
      ))}
      {[-4, -2, 0, 2, 4].map((i) => (
        <mesh key={i} position={[i * 2.1, 0.006, 3.05]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
          <planeGeometry args={[2.4, 0.2]} />
          <meshStandardMaterial color="#ffd23c" roughness={0.9} />
        </mesh>
      ))}
    </group>
  );
};

const Box: React.FC<{ p: [number, number, number]; s: [number, number, number]; c: string; r?: number }> = ({ p, s, c, r = 0.06 }) => {
  const g = useMemo(() => new RoundedBoxGeometry(s[0], s[1], s[2], 4, r), [s, r]);
  return (
    <mesh geometry={g} position={p} castShadow receiveShadow>
      <meshStandardMaterial color={c} roughness={0.8} />
    </mesh>
  );
};
const Cone: React.FC<{ p: [number, number, number]; s?: number }> = ({ p, s = 1 }) => (
  <group position={p} scale={s}>
    <Box p={[0, 0.05, 0]} s={[0.72, 0.1, 0.72]} c="#f26a1b" r={0.04} />
    <mesh position={[0, 0.6, 0]} castShadow>
      <cylinderGeometry args={[0.055, 0.27, 1.05, 40]} />
      <meshStandardMaterial color="#ff7a24" roughness={0.6} />
    </mesh>
    {[0.42, 0.72].map((y) => (
      <mesh key={y} position={[0, y, 0]}>
        <cylinderGeometry args={[0.27 - (y + 0.08 - 0.075) * 0.2048 + 0.008, 0.27 - (y - 0.08 - 0.075) * 0.2048 + 0.008, 0.16, 40]} />
        <meshStandardMaterial color="#ffffff" roughness={0.6} />
      </mesh>
    ))}
  </group>
);
const SHOPS = [
  { x: -7.2, w: 4.4, c: "#f7b7a3", a: "#ef5b5b" },
  { x: -2.5, w: 4.6, c: "#ffd98a", a: "#2fa8a0" },
  { x: 2.3, w: 4.6, c: "#a9d8f0", a: "#ff8a3c" },
  { x: 7.1, w: 4.6, c: "#c9b6ec", a: "#e0559a" },
];
const Shops: React.FC = () => (
  <group>
    <Box p={[0, 0.05, -5.6]} s={[60, 0.3, 2.5]} c="#c3c9d2" r={0.05} />
    {SHOPS.map((s) => (
      <group key={s.x} position={[s.x, 0, -8.6]}>
        <Box p={[0, 3.6, 0]} s={[s.w, 7.4, 3.6]} c={s.c} r={0.12} />
        <Box p={[-0.65, 1.35, 1.8]} s={[2.5, 1.7, 0.12]} c="#ffffff" />
        <Box p={[-0.65, 1.35, 1.84]} s={[2.24, 1.45, 0.12]} c="#6fc0dd" r={0.03} />
        <Box p={[1.45, 1.15, 1.8]} s={[0.95, 2.1, 0.12]} c="#6b4a3c" />
        {[0, 1, 2, 3, 4, 5, 6, 7].map((i) => (
          <mesh key={i} position={[-1.92 + i * 0.55, 2.62, 2.2]} rotation={[0.55, 0, 0]} castShadow>
            <boxGeometry args={[0.55, 0.08, 1.05]} />
            <meshStandardMaterial color={i % 2 ? "#ffffff" : s.a} roughness={0.8} />
          </mesh>
        ))}
        {[-1.2, 1.2].map((x) => (
          <group key={x}>
            <Box p={[x, 4.7, 1.8]} s={[1.2, 1.5, 0.14]} c="#ffffff" />
            <Box p={[x, 4.7, 1.84]} s={[0.98, 1.28, 0.14]} c="#7fc9e4" r={0.03} />
          </group>
        ))}
      </group>
    ))}
    {[-4.7, 4.75].map((x) => (
      <group key={x} position={[x, 0.2, -5.5]}>
        <Box p={[0, 0.3, 0]} s={[0.6, 0.6, 0.6]} c="#c96f4a" />
        {[[0, 1.05, 0, 0.55], [0.3, 0.85, 0.15, 0.36], [-0.3, 0.9, 0.1, 0.38]].map((b, i) => (
          <mesh key={i} position={[b[0], b[1], b[2]]} castShadow>
            <icosahedronGeometry args={[b[3], 4]} />
            <meshStandardMaterial color="#4fb469" roughness={0.9} />
          </mesh>
        ))}
      </group>
    ))}
  </group>
);

const Face: React.FC<{ mood: Mood }> = ({ mood }) => (
  <group rotation={[-Math.PI / 2, 0, 0]} position={[0, THICK / 2, 0]}>
    {[-1, 1].map((s) => (
      <group key={s} position={[s * 0.24, 0.13, 0.015]}>
        <mesh scale={[0.2, 0.225 * (mood.lid ? 0.12 : 1), 0.1]}>
          <sphereGeometry args={[1, 40, 28]} />
          <meshStandardMaterial color="#ffffff" roughness={0.25} />
        </mesh>
        {mood.lid ? null : (
          <group position={[mood.lookX * 0.07, mood.lookY * 0.08, 0.066]}>
            <mesh scale={[0.105, 0.12, 0.055]}>
              <sphereGeometry args={[1, 32, 20]} />
              <meshStandardMaterial color="#1b2030" roughness={0.2} />
            </mesh>
            <mesh position={[0.035, 0.045, 0.045]} scale={[0.032, 0.032, 0.02]}>
              <sphereGeometry args={[1, 16, 12]} />
              <meshBasicMaterial color="#ffffff" />
            </mesh>
          </group>
        )}
      </group>
    ))}
    {mood.mouth === "smile" ? (
      <mesh position={[0, -0.2, 0.03]} rotation={[0, 0, Math.PI * 1.17]}>
        <torusGeometry args={[0.17, 0.028, 12, 40, Math.PI * 0.66]} />
        <meshStandardMaterial color="#1b2030" roughness={0.4} />
      </mesh>
    ) : null}
    {mood.mouth === "flat" ? (
      <mesh position={[0, -0.32, 0.03]} rotation={[0, 0, Math.PI / 2]}>
        <capsuleGeometry args={[0.028, 0.2, 8, 12]} />
        <meshStandardMaterial color="#1b2030" roughness={0.4} />
      </mesh>
    ) : null}
    {mood.mouth === "o" ? (
      <mesh position={[0, -0.34, 0.01]} scale={[0.11, 0.14, 0.03]}>
        <sphereGeometry args={[1, 32, 20]} />
        <meshStandardMaterial color="#1b2030" roughness={0.4} />
      </mesh>
    ) : null}
    {mood.mouth === "grin" ? (
      <group position={[0, -0.22, 0.022]}>
        <mesh rotation={[0, 0, Math.PI]}>
          <circleGeometry args={[0.21, 40, 0, Math.PI]} />
          <meshStandardMaterial color="#1b2030" roughness={0.5} />
        </mesh>
        <mesh position={[0, -0.12, 0.004]} scale={[1, 0.7, 1]}>
          <circleGeometry args={[0.1, 32]} />
          <meshStandardMaterial color="#ff7d86" roughness={0.6} />
        </mesh>
        <mesh position={[0, -0.028, 0.006]}>
          <planeGeometry args={[0.36, 0.05]} />
          <meshStandardMaterial color="#ffffff" roughness={0.5} />
        </mesh>
      </group>
    ) : null}
  </group>
);

const Lid: React.FC<{ round: boolean; mood: Mood }> = ({ round, mood }) => {
  const g = useMemo(() => {
    const b = 0.03;
    const body = new THREE.ExtrudeGeometry(outline(round, LID - b, 0.08), {
      depth: THICK - 2 * b,
      bevelEnabled: true,
      bevelSize: b,
      bevelThickness: b,
      bevelSegments: 4,
      curveSegments: 96,
    });
    body.rotateX(-Math.PI / 2);
    body.translate(0, -THICK / 2 + b, 0);
    const studs: [number, number, number][] = [];
    if (round) {
      for (let i = 0; i < 24; i++) studs.push([Math.cos((i * Math.PI) / 12) * 0.86, Math.sin((i * Math.PI) / 12) * 0.86, -(i * Math.PI) / 12]);
    } else {
      for (let i = 0; i < 6; i++) for (const s of [-1, 1]) {
        studs.push([-0.86 + i * 0.344, s * 0.86, 0]);
        if (i > 0 && i < 5) studs.push([s * 0.86, -0.86 + i * 0.344, Math.PI / 2]);
      }
    }
    return { body, rim: ring(round, LID - 0.045, LID - 0.1, 0.035, 0.01), inner: ring(round, 0.72, 0.67, 0.035, 0.01), studs, stud: new RoundedBoxGeometry(0.075, 0.04, 0.15, 3, 0.018) };
  }, [round]);
  const c = round ? "#5d86b8" : "#c9785a";
  const c2 = round ? "#86aede" : "#eba184";
  return (
    <group>
      <mesh geometry={g.body} castShadow receiveShadow>
        <meshStandardMaterial color={c} roughness={0.42} metalness={0.35} />
      </mesh>
      {[g.rim, g.inner].map((q, i) => (
        <mesh key={i} geometry={q} position={[0, THICK / 2 - 0.006, 0]} castShadow receiveShadow>
          <meshStandardMaterial color={c2} roughness={0.4} metalness={0.3} />
        </mesh>
      ))}
      {g.studs.map(([x, z, r], i) => (
        <mesh key={i} geometry={g.stud} position={[x, THICK / 2 + 0.008, z]} rotation={[0, r + Math.PI / 2, 0]} castShadow>
          <meshStandardMaterial color={c2} roughness={0.4} metalness={0.3} />
        </mesh>
      ))}
      <Face mood={mood} />
    </group>
  );
};

const Dust: React.FC<{ t: number }> = ({ t }) => (
  <group>
    {HITS.filter((h) => h.p > 0.6 && t >= h.t && t < h.t + 0.6).flatMap((h) =>
      Array.from({ length: 34 }, (_, i) => {
        const u = (t - h.t) / 0.6;
        const a = (i / 34) * Math.PI * 2 + random(`d${h.t}${i}`) * 0.3;
        const r = LID + 0.25 + (1 - (1 - u) ** 3) * (0.3 + 0.75 * random(`e${i}`));
        const s = (0.05 + 0.1 * random(`s${i}`)) * Math.sin(Math.PI * Math.min(1, 0.25 + u * 0.75));
        return (
          <mesh key={`${h.t}-${i}`} position={[Math.cos(a) * r, 0.08 + 0.25 * u, Math.sin(a) * r]} scale={Math.max(0.001, s)}>
            <sphereGeometry args={[1, 16, 12]} />
            <meshStandardMaterial color="#f4f1ea" roughness={1} transparent opacity={0.55 * (1 - u)} />
          </mesh>
        );
      }),
    )}
  </group>
);

const Rig: React.FC<{ t: number }> = ({ t }) => {
  const { camera, scene, gl } = useThree();
  useLayoutEffect(() => {
    const c = cameraAt(t, 1080 / 1920);
    const m = camera as THREE.PerspectiveCamera;
    m.fov = c.fov;
    m.near = c.near;
    m.far = c.far;
    m.aspect = c.aspect;
    m.position.copy(c.position);
    m.quaternion.copy(c.quaternion);
    m.updateProjectionMatrix();
    m.updateMatrixWorld();
  }, [camera, t]);
  useLayoutEffect(() => {
    scene.fog = new THREE.Fog("#cfe9f5", 14, 30);
    scene.background = new THREE.Color("#bfe6f5");
    gl.toneMapping = THREE.NoToneMapping;
  }, [scene, gl]);
  return null;
};

export const World: React.FC = () => {
  const frame = useCurrentFrame();
  const { width, height, fps } = useVideoConfig();
  const t = warp(frame / fps);
  const round = shotAt(t) !== "square";
  const p = lidPose(t);
  return (
    <ThreeCanvas width={width} height={height} shadows="soft" gl={{ antialias: true }}>
      <Rig t={t} />
      <hemisphereLight args={["#ffffff", "#d8cdbd", 2.35]} />
      <directionalLight
        position={[-5, 10, 6]}
        intensity={2.5}
        color="#fff3dc"
        castShadow
        shadow-mapSize={[2048, 2048]}
        shadow-camera-left={-8}
        shadow-camera-right={8}
        shadow-camera-top={8}
        shadow-camera-bottom={-8}
        shadow-camera-far={30}
        shadow-bias={-0.0006}
        shadow-normalBias={0.02}
        shadow-radius={5}
      />
      <Street key={String(round)} round={round} />
      <Shops />
      <Cone p={[-2.25, 0, -1.9]} />
      <Cone p={[2.35, 0, -1.5]} />
      <group position={[p.x, p.y, p.z]} rotation={[0, p.turn, 0]}>
        <group rotation={[p.tilt, 0, p.roll]}>
          <group rotation={[0, p.spin, 0]}>
            <Lid round={round} mood={moodAt(t)} />
          </group>
        </group>
      </group>
      <Dust t={t} />
    </ThreeCanvas>
  );
};
