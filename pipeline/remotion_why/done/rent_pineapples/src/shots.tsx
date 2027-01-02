import * as THREE from "three";
import { Bar, blink, Burst, Can, Celery, Crown, Fork, hop, inn, k, type Mood, out, Person, LOOKS, Pineapple, pop, Spark, type V3, wig, Ball, Box, back, Cyl } from "./kit";
import { Ballroom, Cafeteria, Candle, Coin, Countryside, Dining, Fly, Fridge, Greenhouse, NightStreet, Palace, Plate, Pot, Shop, Sign, Snow, Stage, Table, Vase } from "./sets";
import { random } from "remotion";

export const TOTAL = 37.03;
type Light = { key: string; bg: string; fog?: [number, number]; sky?: string; ground?: string; hemi?: number; sun?: V3; si?: number; sc?: string };
type Cam = { q: V3; d: number; yaw?: number; pitch?: number; sh?: number; roll?: number };
type Shot = { t0: number; light: Light; Scene: React.FC<{ t: number }>; cam: (t: number) => Cam };
const day = (key: string, bg = "#bfe6f5"): Light => ({ key, bg });
/** landing squash */
const sq = (t: number, t0: number, a = 0.2): V3 => {
  const w = t < t0 ? 0 : a * Math.exp(-(t - t0) * 8) * Math.cos((t - t0) * 24);
  return [1 + w * 0.6, 1 - w, 1 + w * 0.6];
};
const bob = (t: number, f = 7, a = 0.03) => a * Math.sin(t * f);

/* A: the shop */
const SignHands = (p: V3, r: number): [V3, V3] => [[p[0] - 1.12 * Math.cos(r), p[1] - 1.12 * Math.sin(r), p[2] + 0.06], [p[0] + 1.12 * Math.cos(r), p[1] + 1.12 * Math.sin(r), p[2] + 0.06]];
const ShopHero: React.FC<{ t: number }> = ({ t }) => {
  const flip = k(t, [1.36, 1.68], [0, 1], back);
  const r = 0.06 * Math.sin(t * 9) * k(t, [0, 1.2], [1, 0.3]) + wig(t, 1.68, 0.1);
  const sy = 0.5 + 0.1 * Math.abs(Math.sin(t * 6)) * k(t, [0.2, 1.1], [1, 0]) + 0.35 * Math.sin(Math.PI * k(t, [1.3, 1.72], [0, 1]));
  const mood: Mood = t < 0.95 ? { m: "smirk", x: 0.1, y: 0, lid: blink(t, [0.6]), brow: 0.25 } : t < 1.42 ? { m: "flat", x: -0.6, y: 0, lid: 0.4, brow: -0.1 } : { m: "grin", x: 0, y: 0, lid: blink(t, [2.0]), brow: 0.35 };
  const P: V3 = [0, sy, 1.2];
  return (
    <>
      <Shop />
      <group position={[0, 0.34, 0.1]} scale={sq(t, 1.68, 0.14)} rotation={[0, 0.12 * Math.sin(t * 4), 0.05 * Math.sin(t * 7)]}>
        <Pineapple mood={mood} sway={0.1 * Math.sin(t * 7 + 0.5)} hands={SignHands([0, sy - 0.1, 1.1], r)} />
      </group>
      <group position={[0, 0.24, 0]} rotation={[0, 0.06 * Math.sin(t * 4), 0]}>
        <Sign p={P} flip={flip} a="NOT FOR SALE" b="FOR RENT" rot={r} />
      </group>
      <Burst t={t} t0={1.66} p={[0, 1, 1.6]} n={12} r={2.1} />
    </>
  );
};
const heroCam = (t: number): Cam => ({ q: [0, k(t, [0, 1.3], [1.62, 1.58]), 0.3], d: k(t, [0, 0.58, 0.74, 1.3, 1.5, 2.3], [9.3, 9.1, 8.3, 8.15, 9.1, 8.7], (n) => n), yaw: k(t, [0, 2.3], [-0.16, 0.12], (n) => n), pitch: 0.12 });

const ShopCrowd: React.FC<{ t: number }> = ({ t }) => {
  const up = (a: number) => k(t, [a, a + 0.32], [-3.2, -1.15], back);
  const p = t > 3.3;
  return (
    <>
      <Shop />
      <group position={[0, 0.34, 0.1]} rotation={[0, k(t, [2.5, 2.62, 2.95, 3.07], [0, -0.35, -0.35, 0.35]) * (p ? 0.2 : 1), 0]} scale={sq(t, 3.37, 0.16)}>
        <Pineapple mood={p ? { m: "flat", x: 0, y: 0.2, brow: 0.45 } : { m: "flat", x: t < 2.98 ? -0.9 : 0.9, lid: 0.1 }} sway={bob(t, 8, 0.07)} hands={p ? [[-1.3, 1.5 + bob(t, 9), 0.5], [1.3, 1.5 + bob(t, 9), 0.5]] : [[-0.95, 0.5, 0.7], [0.95, 0.5, 0.7]]} />
      </group>
      <group position={[-1.5, up(2.42), -1.15]} rotation={[0, 0.5, 0]}>
        <Person look={LOOKS.duke} mood={{ m: p ? "o" : "flat", x: 0.8, y: -0.2, brow: 0.4 }} lean={-0.08} hands={[[-0.55, 1.35, 0.6], [0.5, 2.0 + bob(t, 9, 0.05), 0.75]]} />
      </group>
      <group position={[1.5, up(2.68), -1.15]} rotation={[0, -0.5, 0]}>
        <Person look={LOOKS.lady} mood={{ m: "o", x: -0.8, y: -0.2, brow: 0.3 }} lean={0.08} hands={[[-0.5, 1.95 + bob(t, 8, 0.05), 0.7], [0.6, 1.4, 0.5]]} />
      </group>
    </>
  );
};
const PlateShot: React.FC<{ t: number }> = ({ t }) => {
  const c = k(t, [4.1, 4.62], [0, 1], inn);
  const b = k(t, [4.68, 5.0], [0, 1], out);
  const x = 2.15 - 1.05 * c + 2.2 * b;
  return (
    <>
      <Ballroom y={-2.4} />
      <Table />
      <Plate p={[0, 0, 0.1]} s={1.25} />
      <group position={[0, 0.12, 0.1]} scale={sq(t, 4.66, 0.26)}>
        <Pineapple mood={t < 4.66 ? { m: "eek", x: 0.7 * Math.sin(t * 24), brow: -0.35 } : { m: "grin", brow: 0.3 }} sway={0.12 * Math.sin(t * 30) * (1 - b)} hands={t < 4.66 ? [[-0.62, 1.95, 0.75], [0.62, 1.95, 0.75]] : [[-1.25, 1.1, 0.5], [1.25, 1.1, 0.5]]} />
      </group>
      <group position={[-x, 1.5 + 0.9 * b, 0.7]} rotation={[0, 0, -1.2 + 2.6 * b]}><Fork c="#dfe7ef" s={1.15} /></group>
      <group position={[x, 1.5 + 0.9 * b, 0.7]} rotation={[0, 0, 1.2 - 2.6 * b]}><Fork c="#dfe7ef" s={1.15} knife /></group>
      <Burst t={t} t0={4.66} p={[0, 1.6, 1.3]} n={12} r={2} />
      <Candle p={[-2.2, 0, -0.8]} t={t} />
      <Candle p={[2.2, 0, -0.8]} t={t} />
    </>
  );
};
const PartyShot: React.FC<{ t: number }> = ({ t }) => {
  const lift = k(t, [5.1, 5.45], [0, 1], back);
  const step = 0.07 * Math.abs(Math.sin(t * 9));
  const py = 2.0 + 0.75 * lift;
  const oo = t > 5.55;
  return (
    <>
      <Ballroom />
      <group position={[-0.3, step, 0.4]} rotation={[0, 0.1, 0.03 * Math.sin(t * 9)]}>
        <Person look={LOOKS.duke} mood={{ m: "grin", x: 0.5, y: 0.4, lid: 0.25, brow: 0.3 }} hands={[[-0.75, 1.15, 0.3], [0.95, py - 0.12, 0.45]]}>
          <group position={[1.0, py, 0.5]} rotation={[0, 0, 0.08 * Math.sin(t * 9 + 1)]}>
            <Pineapple s={0.62} mood={{ m: "smirk", lid: 0.3, x: -0.3, brow: 0.3 }} sway={0.12 * Math.sin(t * 9)} hands={[[-1.2, 1.5, 0.5], [1.2, 1.6 + 0.3 * Math.sin(t * 14), 0.5]]} />
          </group>
        </Person>
      </group>
      <group position={[-2.05, 0, -1.3]} rotation={[0, 0.5, 0]}><Person look={LOOKS.lady} mood={{ m: oo ? "o" : "smile", x: 0.8, y: 0.5, brow: 0.3 }} hands={oo ? [[-0.6, 2.25, 0.5], [0.6, 2.25, 0.5]] : [[-0.5, 1.3, 0.6], [0.5, 1.3, 0.6]]} /></group>
      <group position={[2.3, 0, -1.5]} rotation={[0, -0.5, 0]}><Person look={LOOKS.lord} mood={{ m: "o", x: -0.6, y: 0.5, brow: 0.3 }} hands={[[-0.6, 2.0 + bob(t, 16, 0.09), 0.6], [0.6, 2.0 + bob(t, 16, 0.09), 0.6]]} /></group>
      <group position={[0.35, 0, -2.5]}><Person look={LOOKS.countess} mood={{ m: "grin", x: 0.3, y: 0.4 }} hands={[[-0.6, 1.6, 0.6], [0.6, 1.6, 0.6]]} /></group>
      <Spark p={[1.55, 4.55, 1.2]} s={0.3 * Math.abs(Math.sin(t * 6))} rot={t} />
      <Spark p={[0.1, 4.2, 1.2]} s={0.24 * Math.abs(Math.cos(t * 5))} rot={-t} c="#ffe27a" />
      {Array.from({ length: 36 }, (_, i) => (
        <Box key={i} p={[(random(`c${i}`) - 0.5) * 6, ((((random(`d${i}`) * 6 - (t - 5.1) * 1.6) % 6) + 6) % 6), (random(`e${i}`) - 0.5) * 3]} s={[0.11, 0.11, 0.02]} rot={[t * 4 + i, t * 3, i]} r={0.005} c={["#ff6b81", "#ffd23c", "#55d6c2", "#ffffff"][i % 4]} shadow={false} />
      ))}
    </>
  );
};
const ColdShot: React.FC<{ t: number }> = ({ t }) => {
  const cold = k(t, [7.3, 7.95], [0.0, 0.95], (n) => n);
  const sh = 0.035 * Math.sin(t * 62) * k(t, [7, 7.6], [0.2, 1]);
  return (
    <>
      <Countryside />
      <group position={[sh, 0.02, 0]} rotation={[0, 0.06 * Math.sin(t * 3), 0]}>
        <Pineapple cold={cold} droop={0.25 * cold} mood={t < 6.95 ? { m: "smile", brow: 0.2 } : { m: "eek", x: t < 7.8 ? 0.6 * Math.sin(t * 5) : 0, lid: blink(t, [8.0]), brow: -0.4 }} sway={sh} hands={[[0.35, 0.95, 1.0], [-0.35, 0.78, 1.05]]} />
        {t > 8.3 ? [-0.5, -0.22, 0.1, 0.42].map((x, i) => (
          <mesh key={i} position={[x, 0.72 - 0.08 * (i % 2), 0.9]} rotation={[Math.PI, 0, 0]} scale={[1, pop(t, 8.3 + i * 0.07), 1]}>
            <coneGeometry args={[0.07, 0.42, 12]} />
            <meshStandardMaterial color="#e4f6ff" roughness={0.05} transparent opacity={0.9} />
          </mesh>
        )) : null}
        <Ball p={[0, 2.16, 0.1]} s={[0.78 * k(t, [7.2, 8.6], [0.01, 1]), 0.17 * k(t, [7.2, 8.6], [0.01, 1]), 0.72 * k(t, [7.2, 8.6], [0.01, 1])]} c="#ffffff" />
      </group>
      <Ball p={[0, -0.02, 0]} s={[1.5, 0.16, 1.3]} c="#dbe7f6" />
      <Snow t={t} z1={0.2} />
    </>
  );
};
const GreenShot: React.FC<{ t: number }> = ({ t }) => {
  const wide = t > 10.98;
  const sh = Math.sin((t - 11) * 11);
  return (
    <>
      <Countryside />
      <Greenhouse t={t} />
      {wide ? <Snow t={t} z0={1.4} z1={3.2} w={10} /> : <Snow t={t} z0={-7} z1={-3} w={10} />}
      <group position={[-0.35, 0.1, -0.5]}>
        <Pot />
        <group visible={t > 9.8} position={[0, 0.5 - 0.5 * (1 - k(t, [9.8, 10.15], [0, 1], back)), 0]} scale={sq(t, 10.12, 0.15)}>
          <Pineapple s={0.82 * k(t, [9.8, 10.15], [0.12, 1], back)} mood={{ m: t < 10.25 ? "o" : "grin", x: wide ? 0.6 : 0, brow: 0.3, lid: blink(t, [10.6]) }} sway={bob(t, 8, 0.1)} hands={[[-1.2, 1.5 + 0.2 * Math.sin(t * 10), 0.4], [1.2, 1.5 - 0.2 * Math.sin(t * 10), 0.4]]} />
        </group>
      </group>
      {wide ? (
        <>
          <group position={[2.5, 0, 0.55]} rotation={[0, -0.75, 0]}>
            <Person look={LOOKS.grump} mood={{ m: "flat", x: -0.3, y: -0.5, brow: -0.2 }} lean={0.1 * sh} hands={[[-0.5, 1.1 + 0.2 * sh, 0.9], [0.35, 1.3 + 0.1 * sh, 0.6]]}>
              <Cyl p={[-0.3, 1.1 + 0.15 * sh, 1.1]} a={0.045} h={1.7} rot={[1.25 + 0.2 * sh, 0, 0]} c="#a5653a" />
              <Box p={[-0.3, 0.85 + 0.3 * sh, 1.95]} s={[0.42, 0.1, 0.5]} c="#59647a" />
              <Ball p={[-0.3, 0.98 + 0.3 * sh, 1.95]} s={[0.17, 0.13, 0.17]} c="#20242f" />
            </Person>
          </group>
          {[0, 1, 2, 3].map((i) => {
            const u = (((t - 11) * 0.9 + i / 4) % 1);
            return <Ball key={i} p={[1.35 + 0.3 * u, 4.2 + 1.9 * u, -1.3]} s={0.16 + 0.34 * u} c="#ffffff" op={0.8 * (1 - u)} shadow={false} />;
          })}
        </>
      ) : null}
    </>
  );
};
const COINS = Array.from({ length: 84 }, (_, i) => {
  const st = [[-1.15, 0.7], [1.15, 0.7], [-1.5, 0.05], [1.5, 0.05], [-0.62, 1.15], [0.62, 1.15], [0, 1.3]][i % 7];
  const lvl = Math.floor(i / 7);
  const max = [12, 12, 12, 12, 5, 5, 3][i % 7];
  return { x: st[0] + 0.05 * (random(`k${i}`) - 0.5), z: st[1] + 0.05 * (random(`m${i}`) - 0.5), y: 0.05 + lvl * 0.105, t: 12.0 + lvl * 0.13 + 0.02 * (i % 7), on: lvl < max };
}).filter((c) => c.on);
const MoneyShot: React.FC<{ t: number }> = ({ t }) => (
  <>
    <Countryside />
    <Greenhouse t={t} glow={0.5} />
    <Box p={[0, 0.05, 0.1]} s={[4.2, 0.3, 2.9]} c="#c98a4e" />
    <group position={[0, 0.2, -0.15]} scale={sq(t, 12.56, 0.2)}>
      <Pineapple mood={t < 12.5 ? { m: "o", x: 0.7 * Math.sin(t * 9), y: -0.3, brow: 0.35 } : { m: "grin", brow: 0.4, lid: blink(t, [13.3]) }} sway={bob(t, 9, 0.09)} hands={t < 12.5 ? [[-0.7, 1.9, 0.7], [0.7, 1.9, 0.7]] : [[-1.25, 2.0 + bob(t, 14, 0.1), 0.35], [1.25, 2.0 + bob(t, 14, 0.1), 0.35]]} />
    </group>
    {COINS.map((c, i) => {
      if (t < c.t - 0.35) return null;
      const u = k(t, [c.t - 0.35, c.t], [0, 1], inn);
      return <Coin key={i} p={[c.x, 0.2 + c.y + 4.6 * (1 - u), c.z]} rot={[(1 - u) * 5, 0, (1 - u) * 3]} />;
    })}
    <Burst t={t} t0={12.56} p={[0, 1.7, 1.2]} n={14} r={2.2} />
  </>
);
const RentShot: React.FC<{ t: number }> = ({ t }) => {
  const c = hop(t, 14.35, 14.68, 0.8);
  const up = k(t, [14.98, 15.3], [0, 1], back);
  const go = k(t, [15.3, 15.75], [0, 1], inn);
  const gx = -0.15 * up - 3.4 * go;
  const flip = k(t, [14.68, 14.92], [0, 1], back);
  return (
    <>
      <Shop />
      <group position={[-1.62 - 3.2 * go, -0.85 + 0.1 * Math.abs(Math.sin(go * 9)), -0.75]} rotation={[0, 0.45 - 0.9 * go, 0]}>
        <Person look={LOOKS.gent} mood={{ m: "grin", x: 0.6, y: -0.1, brow: 0.3 }} hands={up > 0.1 ? [[0.35, 1.5, 1.0], [0.8, 1.9, 0.7]] : [[-0.5, 1.3, 0.5], [0.75, 1.6, 0.8]]} />
      </group>
      <group position={[gx, 0.34 + 0.5 * up, 0.25]} rotation={[0, 0, 0.2 * Math.sin(up * 6) - 0.25 * go]} scale={sq(t, 14.68, 0.1)}>
        <Pineapple mood={t < 14.98 ? { m: "smile", x: 0.3, y: -0.6 } : { m: "grin", brow: 0.4 }} sway={0.1 * Math.sin(t * 10)} hands={t < 14.98 ? [[-0.95, 0.5, 0.75], [0.95, 0.5, 0.75]] : [[-0.95, 0.5, 0.8], [1.25, 1.75 + 0.25 * Math.sin(t * 18), 0.4]]} />
      </group>
      <Sign p={[0.78, 0.62, 1.3]} flip={flip} a="FOR RENT" b="RENTED!" s={0.6} rot={wig(t, 14.9, 0.15)} />
      <Coin p={[-0.9 + 2.0 * c.u, 0.1 + c.y + 0.9 * (1 - c.u), 1.35]} rot={[c.u < 1 ? c.u * 14 : 0, 0, 0]} s={1.1} />
    </>
  );
};
const GX = 5;
const tossX = (t: number) => (t < 15.98 ? -GX : t < 16.47 ? k(t, [15.98, 16.47], [-GX, 0], (n) => n) : t < 16.52 ? 0 : k(t, [16.52, 17.0], [0, GX], (n) => n));
const TossShot: React.FC<{ t: number }> = ({ t }) => {
  const a = hop(t, 15.98, 16.47, 1.25);
  const b = hop(t, 16.52, 17.0, 1.25);
  const y = 2.0 + a.y + b.y;
  const spin = -(a.u + b.u) * Math.PI * 2;
  const br = k(t, [16.3, 17], [0.05, 0.4]);
  const who = ["gent", "lady", "lord"];
  const has = (i: number) => (i === 0 ? t < 16.02 : i === 1 ? t > 16.4 && t < 16.56 : t > 16.93);
  return (
    <>
      <NightStreet t={t} gapX={GX} />
      {who.map((w, i) => {
        const h = has(i);
        const up = i === 0 ? t > 15.9 && t < 16.3 : i === 1 ? t > 16.2 && t < 16.8 : t > 16.7;
        return (
          <group key={w} position={[(i - 1) * GX, 0.3 + 0.12 * Math.abs(Math.sin(t * 9 + i)), -1.1]}>
            <Person look={LOOKS[w]} mood={{ m: "grin", x: i === 0 ? 0.8 : i === 2 ? -0.8 : 0, y: 0.6, brow: 0.3 }} hands={up || h ? [[-0.55, 2.0, 0.95], [0.55, 2.0, 0.95]] : [[-0.65, 1.7, 0.6], [0.65, 1.7, 0.6]]} />
          </group>
        );
      })}
      <group position={[tossX(t), y + 1.0, 0.25]} rotation={[0, 0, spin]}>
        <group position={[0, -1.0, 0]}>
          <Pineapple s={0.78} brown={br} mood={{ m: t < 16.5 ? "grin" : "eek", brow: t < 16.5 ? 0.4 : -0.3 }} droop={br * 0.4} hands={[[-1.3, 1.7, 0.3], [1.3, 1.7, 0.3]]} />
        </group>
      </group>
      {Array.from({ length: 70 }, (_, i) => (
        <Box key={`cf${i}`} p={[(random(`u${i}`) - 0.5) * 17, ((((random(`v${i}`) * 6.5 - (t - 15.5) * 1.5) % 6.5) + 6.5) % 6.5), -1.6 + random(`w${i}`) * 3]} s={[0.12, 0.12, 0.02]} rot={[t * 4 + i, t * 3, i]} r={0.005} c={["#ff6b81", "#ffd23c", "#55d6c2", "#ffffff"][i % 4]} shadow={false} />
      ))}
      <Burst t={t} t0={16.45} p={[0, 3, 1.2]} n={10} r={1.7} c={["#ff6b81", "#ffd23c", "#55d6c2"]} />
      <Burst t={t} t0={16.97} p={[GX, 3, 1.2]} n={10} r={1.7} c={["#ff6b81", "#ffd23c", "#55d6c2"]} />
    </>
  );
};
const RotShot: React.FC<{ t: number }> = ({ t }) => {
  const br = k(t, [17.05, 17.8], [0.4, 0.92]);
  const dr = k(t, [17.2, 17.85], [0.25, 1.0]);
  const away = k(t, [17.6, 17.85], [0, 1], back);
  return (
    <>
      <Ballroom y={-2.4} c="#7f8cc4" c2="#6f7cb5" />
      <Table c="#efe7f4" />
      <Plate p={[0, 0, 0.3]} s={1.15} />
      <group position={[0, 0.12, 0.3]} rotation={[0, 0, 0.1 * dr]} scale={[1 + 0.08 * dr, 1 - 0.1 * dr, 1 + 0.05 * dr]}>
        <Pineapple brown={br} droop={dr} mood={{ m: t < 17.5 ? "flat" : "sad", y: -0.4, lid: 0.25 + 0.35 * dr, brow: -0.3 }} sway={0.06 * Math.sin(t * 4)} hands={[[-0.95, 0.25, 0.7], [0.95, 0.25, 0.7]]} />
      </group>
      {t > 17.25 ? [0, 1, 2, 3].map((i) => <Fly key={i} t={t} i={i} c={[0, 2.35, 0.5]} />) : null}
      <group position={[-1.4 - 0.25 * away, -1.0, -1.3]} rotation={[0, 0.5, 0.28 * away]}><Person look={LOOKS.countess} mood={{ m: away > 0.3 ? "eek" : "smile", x: 0.8, y: -0.1, brow: -0.3 }} hands={away > 0.3 ? [[-0.5, 1.6, 0.6], [0.12, 2.4, 0.75]] : [[-0.5, 1.4, 0.6], [0.5, 1.4, 0.6]]} /></group>
      <group position={[1.4 + 0.25 * away, -1.0, -1.3]} rotation={[0, -0.5, -0.28 * away]}><Person look={LOOKS.duke} mood={{ m: away > 0.3 ? "eek" : "smile", x: -0.8, y: -0.1, brow: -0.3 }} hands={away > 0.3 ? [[-0.12, 2.4, 0.75], [0.5, 1.6, 0.6]] : [[-0.5, 1.4, 0.6], [0.5, 1.4, 0.6]]} /></group>
    </>
  );
};
const CeleryPose: React.FC<{ t: number }> = ({ t }) => {
  const h = k(t, [18.85, 19.1], [0, 1], (n) => n);
  const pose = t > 19.07;
  return (
    <>
      <Dining />
      <Plate p={[0, 0, 0.2]} s={1.1} />
      <group position={[0, 0.1 + 0.25 * Math.abs(Math.sin((t - 18.35) * 8)) * (pose ? 0 : 1), 0.2]} scale={sq(t, 19.1, 0.2)} rotation={[0, 0.18 * Math.sin(t * 5), pose ? 0.08 : 0]}>
        <Celery fan={0.5} mood={pose ? { m: "smirk", lid: 0.35, brow: 0.35, x: 0.4 } : { m: "grin", brow: 0.3, lid: blink(t, [18.7]) }} hands={pose ? [[-0.75, 0.75, 0.55], [0.95, 1.95, 0.5]] : [[-1.0, 1.6 + bob(t, 16, 0.15), 0.4], [1.0, 1.6 - bob(t, 16, 0.15), 0.4]]} />
        {t > 18.8 ? (
          <group position={[0.1, 2.92 + 3 * (1 - h), 0.15]} rotation={[0.1, 0, -0.16]} scale={1.15}>
            <Cyl a={0.62} h={0.06} c="#262c3f" rough={0.35} />
            <Cyl p={[0, 0.4, 0]} a={0.42} b={0.38} h={0.76} c="#262c3f" rough={0.35} />
            <Cyl p={[0, 0.12, 0]} a={0.395} h={0.14} c="#e86a5b" />
          </group>
        ) : null}
      </group>
      <Spark p={[1.0, 3.3, 1.3]} s={pose ? 0.34 * Math.abs(Math.sin((t - 19.07) * 6)) : 0} rot={t} />
      <Candle p={[-1.75, 0, -0.5]} t={t} />
      <Candle p={[1.75, 0, -0.5]} t={t} />
    </>
  );
};
const VaseShot: React.FC<{ t: number }> = ({ t }) => {
  const v = pop(t, 19.7, 0.26);
  const j = hop(t, 20.3, 20.72, 1.4);
  const fan = k(t, [21.2, 21.5], [0.35, 1.25], back);
  const wow = t > 20.72;
  const cy = 3.0 * (1 - j.u) * (t < 20.3 ? 1 : 1 - j.u) + 0.3;
  const show = t > 20.3;
  return (
    <>
      <Dining />
      <group position={[-1.62, -1.75, -1.5]} rotation={[0, 0.4, 0]}><Person look={LOOKS.gent} mood={{ m: wow ? "grin" : "o", x: 0.8, y: wow ? 0 : 0.4, brow: 0.35 }} hands={wow ? [[-0.25, 1.95 + bob(t, 20, 0.1), 0.95], [0.25, 1.95 - bob(t, 20, 0.1), 0.95]] : [[-0.5, 1.5, 0.7], [0.5, 1.5, 0.7]]} /></group>
      <group position={[1.62, -1.75, -1.5]} rotation={[0, -0.4, 0]}><Person look={LOOKS.miss} mood={{ m: t > 21.25 ? "grin" : "o", x: -0.8, y: wow ? 0 : 0.4, brow: 0.35 }} hands={wow ? [[-0.55, 2.3, 0.6], [0.55, 2.3, 0.6]] : [[-0.5, 1.5, 0.7], [0.5, 1.5, 0.7]]} /></group>
      <group position={[0, 0, 0.2]}>
        <group scale={[v, v, v]}><Vase /></group>
        {show ? (
          <group position={[0, Math.max(0.68, cy + j.y * 0.3), 0]} scale={sq(t, 20.72, 0.16)}>
            <Celery s={0.92} fan={fan} mood={t < 20.7 ? { m: "eek", y: -0.6, brow: 0.3 } : t < 21.2 ? { m: "o", brow: 0.3 } : { m: "grin", brow: 0.35 }} hands={t < 20.72 ? [[-0.9, 2.2, 0.3], [0.9, 2.2, 0.3]] : [[-0.75, 1.35, 0.75], [0.75, 1.35, 0.75]]} />
          </group>
        ) : null}
      </group>
      <Burst t={t} t0={21.25} p={[0, 2.6, 1.1]} n={14} r={2.1} />
      <Burst t={t} t0={19.8} p={[0, 0.9, 1.1]} n={9} r={1.3} />
      {[-1.75, 1.75].map((x) => <group key={x}><Plate p={[x, 0, 0.55]} s={0.6} /><group position={[x + 0.75 * Math.sign(-x) * 0 - 0.75 * Math.sign(x), 0.06, 0.6]} rotation={[-Math.PI / 2, 0, 0]}><Fork c="#e3e9ef" s={0.5} /></group></group>)}
      <Candle p={[-2.55, 0, -0.3]} t={t} />
      <Candle p={[2.55, 0, -0.3]} t={t} />
    </>
  );
};
const FridgeShot: React.FC<{ t: number }> = ({ t }) => {
  const o = k(t, [21.97, 22.45], [0, 1], out);
  const aw = t > 22.32;
  return (
    <>
      <Fridge open={o} />
      <group visible={t > 22.03} position={[0, 0, -0.95 + 0.75 * k(t, [23.0, 23.3], [0, 1], back)]} rotation={[0, 0.08 * Math.sin(t * 7), wig(t, 22.35, 0.12)]} scale={sq(t, 23.2, 0.12)}>
        <Can s={1.08} mood={!aw ? { m: "flat", lid: 1 } : t < 23.0 ? { m: "o", brow: 0.35 } : { m: "grin", brow: 0.35, lid: blink(t, [23.55]) }} hands={t > 23.0 ? [[-0.85, 0.7, 0.35], [1.0, 1.75 + 0.16 * Math.sin(t * 20), 0.4]] : [[-0.75, 0.55, 0.3], [0.75, 0.55, 0.3]]} />
      </group>
    </>
  );
};
const PodiumShot: React.FC<{ t: number }> = ({ t }) => {
  const al = t > 25.26;
  const A = hop(t, 25.92, 26.42, 2.0);
  const G = hop(t, 25.99, 26.3, 0.25);
  const ax = 0.88 - 1.76 * A.u;
  const ay = 0.9 + 0.7 * A.u + A.y;
  const gx = -0.88 + 1.76 * G.u;
  const gy = 1.6 - 0.7 * G.u + G.y;
  const close = t < 25.05;
  return (
    <>
      <Stage t={t} />
      <group position={[gx, gy, 0]} rotation={[0, 0.1 * Math.sin(t * 5), -0.5 * Math.sin(Math.PI * G.u)]} scale={G.u < 1 ? [1, 1, 1] : sq(t, 26.3, 0.25)}>
        <Bar c="#ffb81f" s={0.84} mood={t < 25.95 ? { m: "smirk", lid: 0.3, x: close ? 0 : 0.7, brow: 0.35 } : t < 26.42 ? { m: "eek", x: -0.3, y: 0.5, brow: -0.3 } : { m: "o", x: -0.8, y: 0.6, brow: -0.35 }} hands={t < 25.95 ? [[-1.05, 0.35, 0.45], [1.05, 1.0 + bob(t, 12, 0.08), 0.35]] : [[-1.05, 1.2, 0.3], [1.05, 1.2, 0.3]]} />
      </group>
      <group position={[ax, ay, 0.05]} rotation={[0, A.u * Math.PI * 2, 0]} scale={al ? sq(t, t > 26.41 ? 26.42 : 25.3, 0.25) : [1, 1, 1]}>
        {al ? (
          <Bar c="#b4c6da" s={0.84 * pop(t, 25.25, 0.22)} mood={t < 25.95 ? { m: "grin", x: -0.6, y: 0.3, brow: 0.3 } : { m: "grin", brow: 0.4 }} hands={t > 26.42 ? [[-1.05, 1.5 + bob(t, 16, 0.1), 0.3], [1.05, 1.5 + bob(t, 16, 0.1), 0.3]] : [[-1.0, 0.4, 0.45], [1.0, 0.4, 0.45]]} />
        ) : (
          <group scale={1 - 0.15 * Math.sin(Math.max(0, t - 25.05) * 15)}><Can s={0.8} mood={{ m: "smile", x: -0.8, y: 0.3 }} hands={[[-0.8, 0.6, 0.3], [0.8, 0.6, 0.3]]} /></group>
        )}
      </group>
      {t > 25.14 && t < 25.62 ? Array.from({ length: 12 }, (_, i) => {
        const u = (t - 25.14) / 0.48;
        const a = (i / 12) * 6.283;
        const inner = i % 3 === 0;
        const rr = inner ? 0.28 : 0.3 + 0.85 * out(u);
        return <Ball key={i} p={[0.88 + Math.sin(a) * rr, 1.6 + Math.cos(a) * rr, inner ? 0.95 : 0.8]} s={(inner ? 0.78 : 0.42) * Math.sin(Math.PI * Math.min(1, 0.3 + 0.7 * u))} c="#ffffff" shadow={false} />;
      }) : null}
      <Burst t={t} t0={26.42} p={[-0.88, 2.6, 1]} n={14} r={2} />
      <Spark p={[-0.2, 2.75, 1]} s={close ? 0.28 * Math.abs(Math.sin(t * 7)) : 0} rot={t} c="#fff3c0" />
    </>
  );
};
const EMP: V3 = [0, -1.55, -1.35];
const fly = (t: number, a: number, b: number, A: V3, B: V3, h: number): V3 => {
  const q = hop(t, a, b, h);
  return [A[0] + (B[0] - A[0]) * q.u, A[1] + (B[1] - A[1]) * q.u + q.y, A[2] + (B[2] - A[2]) * q.u];
};
const EmperorShot: React.FC<{ t: number }> = ({ t }) => {
  const giv = t > 28.55;
  const L = fly(t, 28.95, 29.42, [-0.86, 1.1, -0.45], [-0.95, 1.2, -0.4], 1.5);
  const R = fly(t, 29.1, 29.56, [0.86, 1.1, -0.45], [0.95, 1.2, -0.4], 1.5);
  return (
    <>
      <Palace t={t} />
      <group position={EMP}><Person look={LOOKS.emperor} nod={giv ? 0.04 : -0.06 + 0.04 * Math.sin(t * 6)} mood={t < 27.6 ? { m: "smirk", lid: 0.35, brow: 0.3 } : { m: "grin", x: giv ? 0.7 * Math.sin(t * 7) : 0, brow: 0.3, lid: blink(t, [28.1]) }} hands={giv ? [[k(t, [28.98, 29.15], [-0.88, -0.45]), k(t, [28.98, 29.15], [2.2, 1.75]), 0.85], [k(t, [29.12, 29.3], [0.88, 0.45]), k(t, [29.12, 29.3], [2.2, 1.75]), 0.85]] : [[-0.5, 1.75, 0.75], [0.3, 2.28 + bob(t, 11, 0.04), 0.78]]} /></group>
      <group position={[-1.85, -1.6, -1.1]} rotation={[0, 0.35, 0]}><Person look={LOOKS.lord} mood={{ m: t > 29.4 ? "grin" : "smile", x: 0.6, y: 0.2, brow: 0.3 }} hands={[[-0.5, 1.75, 0.8], [0.5, 2.35, 0.85]]} /></group>
      <group position={[1.85, -1.6, -1.1]} rotation={[0, -0.35, 0]}><Person look={LOOKS.lady} mood={{ m: t > 29.5 ? "grin" : "smile", x: -0.6, y: 0.2, brow: 0.3 }} hands={[[-0.5, 2.35, 0.85], [0.5, 1.75, 0.8]]} /></group>
      {giv ? (
        <>
          <group position={L} rotation={[0, 0, hop(t, 28.95, 29.42, 1).u * 6.283]}><Fork c="#e2eaf2" s={0.66 * pop(t, 28.6)} /></group>
          <group position={R} rotation={[0, 0, -hop(t, 29.1, 29.56, 1).u * 6.283]}><Fork c="#e2eaf2" s={0.66 * pop(t, 28.7)} /></group>
          <Burst t={t} t0={29.42} p={[-0.95, 1.9, 0.3]} n={8} r={0.9} />
          <Burst t={t} t0={29.56} p={[0.95, 1.9, 0.3]} n={8} r={0.9} />
        </>
      ) : null}
      {[-1.5, 0, 1.5].map((x) => <Plate key={x} p={[x, 0, 0.7]} s={0.58} />)}
    </>
  );
};
const AlForkShot: React.FC<{ t: number }> = ({ t }) => (
  <>
    <Palace t={t} />
    <group position={[-0.5, -1.35, -1.0]} rotation={[0, 0.2, 0]}>
      <Person look={LOOKS.lord} nod={-0.05} mood={{ m: "grin", x: 0.75, y: 0.15, brow: 0.4 }} hands={[[-0.55, 1.75, 0.8], [1.0, 2.0 + bob(t, 8, 0.05), 1.1]]}>
        <group position={[1.0, 2.0 + bob(t, 8, 0.05), 1.1]} rotation={[0, 0.35 * Math.sin(t * 5), -0.14]}><group position={[0, 0.5, 0]}><Fork c="#e6eef6" s={1 + 0.12 * k(t, [30.2, 30.45], [0, 1], back)} /></group></group>
      </Person>
    </group>
    <Spark p={[1.0, 2.3, 0.95]} s={0.5 * Math.abs(Math.sin((t - 29.8) * 5.5))} rot={t * 1.5} />
    <Spark p={[0.45, 1.5, 0.95]} s={0.3 * Math.abs(Math.cos((t - 29.8) * 6))} rot={-t} />
    <Spark p={[1.15, 0.7, 0.95]} s={0.26 * Math.abs(Math.sin((t - 29.6) * 7))} rot={t} />
    <Plate p={[-0.3, 0, 0.7]} s={0.75} />
  </>
);
const GoldForkShot: React.FC<{ t: number }> = ({ t }) => {
  const flop = k(t, [32.0, 32.3], [0, 1], back);
  const tap = Math.abs(Math.sin(t * 8)) * 0.12 * (t < 31.5 ? 1 : 0.3);
  return (
    <>
      <Palace t={t} />
      <group position={[-1.15, -1.6, -1.0]} rotation={[0.16 * flop, 0.15, 0.1 * flop]}><Person look={LOOKS.grump} nod={0.1 + 0.15 * flop} mood={{ m: "sad", x: 0.5, y: t < 31.5 ? -0.2 : 0.75, lid: 0.4, brow: 0.25 }} hands={[[-0.5, 1.75, 0.85], [0.78, 2.0 + tap, 0.9]]}><group position={[0.78, 2.0 + tap, 0.9]} rotation={[0, 0.15, -0.12]}><group position={[0, 0.42, 0]}><Fork c="#ffb81f" s={0.8} /></group></group></Person></group>
      <group position={[1.2, -1.6, -1.1]} rotation={[0.16 * flop, -0.15, -0.1 * flop]}><Person look={LOOKS.grump2} nod={0.1 + 0.1 * flop} mood={{ m: "flat", x: -0.6, y: 0, lid: 0.5, brow: 0.2 }} hands={[[-0.78, 2.0 + 0.12 - tap, 0.9], [0.5, 1.75, 0.8]]}><group position={[-0.78, 2.12 - tap, 0.9]} rotation={[0, -0.15, 0.12]}><group position={[0, 0.42, 0]}><Fork c="#ffb81f" s={0.8} /></group></group></Person></group>
      {[-1.2, 1.2].map((x) => <Plate key={x} p={[x, 0, 0.75]} s={0.58} />)}
    </>
  );
};
const LunchShot: React.FC<{ t: number }> = ({ t }) => {
  const c = (i: number) => k(t, [33.95 + i * 0.1, 34.2 + i * 0.1], [3.4, 0], inn);
  const k1 = t > 34.18;
  const j = (i: number) => 0.14 * Math.abs(Math.sin((t - 32.7) * 8 + i)) * (t < 33.6 || t > 34.4 ? 1 : 0);
  const lk = t > 33.75 && !k1;
  const M = (i: number): Mood => (lk ? { m: "o", y: 1, brow: 0.35 } : { m: "grin", brow: 0.35, lid: blink(t, [33.2 + i * 0.07]) });
  return (
    <>
      <Cafeteria />
      <group position={[0, 0.12 + j(0), -0.15]} scale={sq(t, 34.2, 0.2)}>
        <Pineapple s={0.86} mood={M(0)} sway={bob(t, 8, 0.08)} hands={k1 ? [[-1.2, 1.9, 0.5], [1.2, 1.9, 0.5]] : [[-1.0, 0.6, 0.7], [1.0, 0.6, 0.7]]} />
        {t > 33.9 ? <group position={[0, 1.72 + c(0), 0]}><Crown s={0.62} /></group> : null}
      </group>
      <group position={[-1.18, 0.12 + j(1), 0.55]} rotation={[0, 0.2, 0]} scale={sq(t, 34.3, 0.2)}>
        <Celery s={0.72} fan={0.55} mood={M(1)} hands={k1 ? [[-0.8, 2.0, 0.4], [0.7, 2.0, 0.4]] : undefined} />
        {t > 33.9 ? <group position={[0, 2.14 + c(1), 0.05]} rotation={[0, 0, 0.1]}><Crown s={0.6} /></group> : null}
      </group>
      <group position={[1.15, 0.12 + j(2), 0.55]} rotation={[0, -0.2, 0]} scale={sq(t, 34.4, 0.2)}>
        <Can s={0.76} mood={M(2)} hands={k1 ? [[-0.95, 1.9, 0.3], [0.95, 1.9, 0.3]] : [[-0.85, 0.7, 0.3], [0.85, 0.7, 0.3]]} />
        {t > 33.9 ? <group position={[0, 1.6 + c(2), 0]} rotation={[0, 0, -0.08]}><Crown s={0.5} /></group> : null}
      </group>
      <Burst t={t} t0={34.22} p={[0, 2.4, 1.4]} n={16} r={2.4} />
    </>
  );
};
const LeaveShot: React.FC<{ t: number }> = ({ t }) => {
  const u = k(t, [35.28, 35.5], [0, 1], inn);
  const cr = k(t, [35.1, 35.28], [0, 1]);
  return (
    <>
      <Cafeteria />
      <group position={[0, 0.12 + 6 * u, -0.15]} scale={[1 + 0.12 * cr * (1 - u), 1 - 0.2 * cr * (1 - u) + 0.2 * u, 1]}>
        <Pineapple s={0.86} mood={t < 34.95 ? { m: "grin", brow: 0.35 } : { m: "eek", x: t < 35.1 ? 0.9 : -0.4, brow: -0.35 }} sway={0.14 * Math.sin(t * 22)} hands={t < 34.95 ? [[-1.0, 0.6, 0.7], [1.0, 0.6, 0.7]] : [[-0.75, 1.75, 0.75], [0.75, 1.75, 0.75]]} />
        <group position={[0, 1.72, 0]}><Crown s={0.62} /></group>
      </group>
      <group position={[-1.18, 0.12, 0.55]} rotation={[0, 0.5, 0]}><Celery s={0.72} fan={0.55} mood={{ m: t < 34.95 ? "flat" : "o", x: 0.8, y: 0.3 + u * 0.7, brow: 0.3 }} /><group position={[0, 2.14, 0.05]} rotation={[0, 0, 0.1]}><Crown s={0.6} /></group></group>
      <group position={[1.15, 0.12, 0.55]} rotation={[0, -0.5, 0]}><Can s={0.76} mood={{ m: t < 34.95 ? "flat" : "o", x: -0.8, y: 0.3 + u * 0.7, brow: 0.3 }} hands={[[-0.85, 0.7, 0.3], [0.85, 0.7, 0.3]]} /><group position={[0, 1.6, 0]} rotation={[0, 0, -0.08]}><Crown s={0.5} /></group></group>
    </>
  );
};
const BackShot: React.FC<{ t: number }> = ({ t }) => {
  const f = k(t, [35.44, 35.78], [3.4, 0], inn);
  const e = t - TOTAL; // ends exactly on the pose of frame 0
  const on = k(t, [36.28, 36.56], [0, 1], back);
  const r = 0.06 * Math.sin(e * 9) * k(t, [36.5, TOTAL], [0.3, 1]);
  const sy = 0.5 + 0.1 * Math.abs(Math.sin(e * 6)) * k(t, [36.5, TOTAL], [0, 1]);
  const y = sy - 1.9 * (1 - on);
  return (
    <>
      <Shop />
      <group position={[0, 0.34 + f, 0.1]} scale={sq(t, 35.8, 0.3)} rotation={[0, 0.12 * Math.sin(e * 4), 0.05 * Math.sin(e * 7)]}>
        <Pineapple mood={t < 36.2 ? { m: "o", brow: 0.35, lid: blink(t, [35.95]) } : { m: "smirk", x: 0.1, y: 0, brow: 0.25, lid: blink(t, [36.7]) }} sway={0.1 * Math.sin(e * 7 + 0.5)} hands={t < 36.28 ? [[-1.2, 1.7, 0.4], [1.2, 1.7, 0.4]] : SignHands([0, sy - 0.1, 1.1], r)} />
      </group>
      <group position={[0, 0.24, 0]} rotation={[0, 0.06 * Math.sin(e * 4), 0]}>
        {t > 36.28 ? <Sign p={[0, y, 1.2]} flip={0} a="NOT FOR SALE" b="FOR RENT" rot={r} /> : null}
      </group>
    </>
  );
};

const L = {
  shop: day("shop", "#2f8f88"),
  ball: { ...day("ball", "#8fb4e8"), sc: "#fff0d0" } as Light,
  cold: { key: "cold", bg: "#c9dcea", sky: "#eef6ff", ground: "#c3cfe0", hemi: 1.9, si: 1.7, sc: "#f4f6ff", fog: [14, 30] } as Light,
  night: { key: "night", bg: "#28306b", sky: "#a9b4ff", ground: "#6a5a9a", hemi: 1.45, si: 1.5, sc: "#dfe3ff", fog: [16, 34] } as Light,
  rot: { ...day("rot", "#7f8cc4"), hemi: 1.45, si: 1.9 } as Light,
  dine: { ...day("dine", "#2f7d6b"), sc: "#ffe9c4" } as Light,
  fridge: { key: "fridge", bg: "#2c3862", sky: "#b9c8ff", ground: "#5a6190", hemi: 1.15, si: 1.25, sc: "#dfe8ff" } as Light,
  stage: { ...day("stage", "#5a3fb0"), hemi: 1.6 } as Light,
  pal: { ...day("pal", "#b8304a"), sc: "#ffeccb" } as Light,
  caf: { ...day("caf", "#c9e4ec"), hemi: 1.55, si: 2.1 } as Light,
};
const punch = (t: number, t0: number, a: number, b: number) => k(t, [t0, t0 + 0.16], [a, b], out);
export const SHOTS: Shot[] = [
  { t0: 0, light: L.shop, Scene: ShopHero, cam: heroCam },
  { t0: 2.28, light: L.shop, Scene: ShopCrowd, cam: (t) => ({ q: [0, punch(t, 3.34, 1.75, 1.75), 0], d: punch(t, 3.34, k(t, [2.28, 3.34], [11, 10.4]), k(t, [3.5, 4.15], [8.2, 7.8])), pitch: 0.12, yaw: k(t, [2.28, 4.15], [0.14, -0.1], (n) => n) }) },
  { t0: 4.15, light: { ...L.ball, key: "plate" }, Scene: PlateShot, cam: (t) => ({ q: [0, 1.7, 0.2], d: punch(t, 4.66, k(t, [4.15, 4.66], [10.4, 9.6]), 10.2), pitch: 0.14, yaw: -0.1 }) },
  { t0: 5.08, light: L.ball, Scene: PartyShot, cam: (t) => ({ q: [k(t, [5.08, 5.9], [0.45, 0.05]), k(t, [5.08, 5.9], [3.0, 2.6]), 0], d: k(t, [5.08, 5.9, 6.5], [7.6, 10.8, 10.4]), pitch: 0.06, yaw: k(t, [5.08, 6.5], [-0.25, 0.1], (n) => n) }) },
  { t0: 6.48, light: L.cold, Scene: ColdShot, cam: (t) => (t < 7.72 ? { q: [0.2, 1.95, -0.5], d: k(t, [6.48, 7.72], [11.5, 10.2], (n) => n), pitch: 0.1, yaw: k(t, [6.48, 7.72], [-0.2, -0.08], (n) => n) } : { q: [0, 1.55, 0.3], d: punch(t, 8.32, k(t, [7.72, 8.32], [8.3, 7.9]), k(t, [8.5, 9.65], [7.2, 6.9])), pitch: 0.05, yaw: k(t, [7.72, 9.65], [0.2, -0.05], (n) => n) }) },
  { t0: 9.66, light: { ...L.cold, key: "green" }, Scene: GreenShot, cam: (t) => (t < 10.98 ? { q: [-0.2, 2.0, -0.5], d: k(t, [9.66, 10.98], [8.6, 7.8]), pitch: 0.08, yaw: k(t, [9.66, 10.98], [-0.2, 0.05], (n) => n) } : { q: [0.62, 2.35, -0.5], d: k(t, [10.98, 11.9], [14.4, 13.6]), pitch: 0.12, yaw: 0.18 }) },
  { t0: 11.9, light: { ...L.cold, key: "money", hemi: 1.9, si: 2.1, sc: "#fff0cf" }, Scene: MoneyShot, cam: (t) => ({ q: [0, 1.95, 0.2], d: punch(t, 12.54, k(t, [11.9, 12.54], [9.8, 9.2]), k(t, [12.7, 14.2], [8.6, 9.6])), pitch: 0.16, yaw: k(t, [11.9, 14.2], [0.2, -0.16], (n) => n) }) },
  { t0: 14.22, light: { ...L.shop, key: "rent" }, Scene: RentShot, cam: (t) => ({ q: [-0.3, 1.65, 0], d: k(t, [14.22, 15, 15.4], [11, 10.4, 10.6]), pitch: 0.1, yaw: 0.1 }) },
  { t0: 15.58, light: L.night, Scene: TossShot, cam: (t) => ({ q: [tossX(t) * 0.97, 3.05, -0.4], d: 12.2, pitch: 0.05, yaw: 0.05 }) },
  { t0: 17.1, light: L.rot, Scene: RotShot, cam: (t) => ({ q: [0, 1.6, 0.2], d: punch(t, 17.76, k(t, [17.1, 17.76], [10.2, 9.8]), 9.3), pitch: 0.1, yaw: k(t, [17.1, 18.3], [0.12, -0.06], (n) => n) }) },
  { t0: 18.34, light: { ...L.dine, key: "cel" }, Scene: CeleryPose, cam: (t) => ({ q: [0, k(t, [18.8, 19.07], [1.95, 2.3]), 0.2], d: punch(t, 19.07, k(t, [18.34, 19.07], [9.2, 8.8]), 8.5), pitch: 0.04, yaw: k(t, [18.34, 19.75], [-0.22, 0.16], (n) => n) }) },
  { t0: 19.72, light: L.dine, Scene: VaseShot, cam: (t) => ({ q: [0, 1.95, 0], d: punch(t, 21.25, k(t, [19.72, 21.2], [10.8, 10.0]), 9.2), pitch: 0.1, yaw: k(t, [19.72, 21.9], [0.12, -0.1], (n) => n) }) },
  { t0: 21.95, light: L.fridge, Scene: FridgeShot, cam: (t) => ({ q: [0, k(t, [22.7, 23.3], [1.9, 1.2]), 0], d: k(t, [21.95, 22.7, 23.3, 24], [11.4, 10.6, 7.2, 6.7]), pitch: 0.07, yaw: k(t, [21.95, 24], [0.12, 0], (n) => n) }) },
  { t0: 23.98, light: L.stage, Scene: PodiumShot, cam: (t) => (t < 25.05 ? { q: [-0.8, 1.38, 0], d: k(t, [23.98, 25.05], [7.2, 6.6], (n) => n), pitch: 0.02, yaw: k(t, [23.98, 25.05], [-0.25, 0.1], (n) => n) } : { q: [0, 1.75, 0], d: punch(t, 26.42, k(t, [25.05, 26.42], [12, 11.6]), 10.9), pitch: 0.08, yaw: 0.04, sh: t > 26.42 ? 0.06 * Math.exp(-(t - 26.42) * 9) * Math.cos((t - 26.42) * 55) : 0 }) },
  { t0: 27.0, light: L.pal, Scene: EmperorShot, cam: (t) => (t < 28.52 ? { q: [0, 1.15, -1.2], d: k(t, [27, 27.9, 28.52], [7.4, 6.4, 6.1]), pitch: 0.03, yaw: k(t, [27, 28.52], [-0.2, 0.08], (n) => n) } : { q: [0, 1.05, -0.8], d: k(t, [28.52, 29.8], [11.9, 11.2]), pitch: 0.08, yaw: 0.05 }) },
  { t0: 29.8, light: { ...L.pal, key: "al" }, Scene: AlForkShot, cam: (t) => ({ q: [0.1, 1.15, 0], d: k(t, [29.8, 30.8], [7.9, 7.3], (n) => n), pitch: 0.05, yaw: k(t, [29.8, 30.8], [-0.12, 0.08], (n) => n) }) },
  { t0: 30.8, light: { ...L.pal, key: "gold", hemi: 1.45, si: 1.9 }, Scene: GoldForkShot, cam: (t) => ({ q: [t < 31.52 ? 0 : -0.8, t < 31.52 ? 0.95 : 0.9, -0.5], d: t < 31.52 ? k(t, [30.8, 31.52], [9.2, 8.8]) : k(t, [31.52, 32.65], [6.9, 6.6]), pitch: 0.07, yaw: t < 31.52 ? 0.06 : 0.14 }) },
  { t0: 32.66, light: L.caf, Scene: LunchShot, cam: (t) => (t < 33.66 ? { q: [k(t, [32.75, 33.1, 33.2, 33.5], [-1.0, 0, 0.1, 1.05]), 1.45, 0.4], d: 6.9, pitch: 0.08, yaw: 0 } : { q: [0, 1.75, 0.2], d: punch(t, 34.2, k(t, [33.66, 34.2], [10.6, 11.0]), 10.4), pitch: 0.12, yaw: k(t, [33.66, 34.6], [-0.12, 0.12], (n) => n) }) },
  { t0: 34.66, light: { ...L.caf, key: "caf2" }, Scene: LeaveShot, cam: (t) => ({ q: [0, 1.6 + 0.5 * k(t, [35.28, 35.5], [0, 1]), 0.1], d: k(t, [34.66, 35.1], [8.3, 7.9]), pitch: 0.09, yaw: 0.06 }) },
  { t0: 35.5, light: { ...L.shop, key: "back" }, Scene: BackShot, cam: (t) => {
    const h = heroCam(0);
    const u = k(t, [35.5, 36.9], [0, 1]);
    return { q: h.q, d: 10 + (h.d - 10) * u, yaw: 0.14 + ((h.yaw ?? 0) - 0.14) * u, pitch: h.pitch, sh: t > 35.8 ? 0.05 * Math.exp(-(t - 35.8) * 9) * Math.cos((t - 35.8) * 55) : 0 };
  } },
];
export const shotAt = (t: number) => {
  let i = 0;
  SHOTS.forEach((s, j) => { if (t >= s.t0 - 1e-6) i = j; });
  return i;
};
export const cameraAt = (t: number) => {
  const c = SHOTS[shotAt(t)].cam(t);
  const m = new THREE.PerspectiveCamera(34, 1080 / 1920, 0.1, 90);
  const yaw = c.yaw ?? 0;
  const pi = c.pitch ?? 0;
  const sh = c.sh ?? 0;
  m.position.set(c.q[0] + Math.sin(yaw) * Math.cos(pi) * c.d, c.q[1] + Math.sin(pi) * c.d + sh, c.q[2] + Math.cos(yaw) * Math.cos(pi) * c.d);
  m.lookAt(c.q[0], c.q[1] + sh, c.q[2]);
  m.setViewOffset(1080, 1920, 0, 200, 1080, 1920); // the target sits at y = 760, above the captions
  m.updateProjectionMatrix();
  m.updateMatrixWorld();
  return m;
};
