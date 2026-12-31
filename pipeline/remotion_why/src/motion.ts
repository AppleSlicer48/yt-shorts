import { Easing, interpolate } from "remotion";
import * as THREE from "three";

export const HOLE = 1; // half the hole: 24 in wide = 2 units, so 1 unit = 12 in
export const LID = 13 / 12; // half the lid: 26 in wide
export const THICK = 0.14;
export const REST = -0.09; // lid centre when it sits in its seat
const io = Easing.inOut(Easing.cubic);
const out = Easing.out(Easing.cubic);
const inn = Easing.in(Easing.quad);
type Ease = (n: number) => number;
export const k = (t: number, a: number[], b: number[], e: Ease = io) =>
  interpolate(t, a, b, { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: e });
// The scene is animated on its own clock. warp() maps voice time to scene time,
// so a new recording only needs new numbers in VOICE.
const VOICE = [0, 0.03, 2.67, 4.03, 6.475, 9.128, 11.84, 14.6];
const SCENE = [0, 0.1, 2.7, 4.03, 6.67, 9.375, 12.4, 15];
export const warp = (t: number) => interpolate(t, VOICE, SCENE, { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
export const CUT = { square: 2.65, round2: 9.28 };
export type Shot = "hook" | "square" | "round";
export const shotAt = (t: number): Shot => (t < CUT.square ? "hook" : t < CUT.round2 ? "square" : "round");

export type LidPose = { x: number; y: number; z: number; turn: number; tilt: number; spin: number; roll: number };
const flat: LidPose = { x: 0, y: REST, z: 0, turn: 0, tilt: 0, spin: 0, roll: 0 };
const D = Math.PI / 180;
// a coin settling after it lands at t0
const wobble = (t: number, t0: number, amp: number, len = 0.55) => {
  if (t < t0 || t > t0 + len) return { tilt: 0, roll: 0, y: 0 };
  const u = (t - t0) / len;
  const a = amp * (1 - u) ** 1.6;
  const ph = 2 * Math.PI * (2.2 * u + 1.6 * u * u);
  return { tilt: a * Math.cos(ph), roll: a * Math.sin(ph), y: Math.sin(a) * LID * 0.8 };
};
// round lid on edge can only sink until its chord is as wide as the hole
export const STUCK = Math.sqrt(LID * LID - HOLE * HOLE);

export const lidPose = (t: number): LidPose => {
  const s = shotAt(t);
  if (s === "hook") {
    if (t < 0.62) {
      const x = k(t, [0, 0.62], [-2.45, -1.72], (n) => n);
      return { ...flat, x, y: LID + 0.02, tilt: 90 * D, spin: -(x + 0) / LID };
    }
    if (t < 1.42) {
      const u = (t - 0.62) / 0.8;
      return {
        ...flat,
        x: -1.72 * (1 - u),
        y: (LID + 0.02) * (1 - u) + REST * u + 4 * 1.15 * u * (1 - u),
        tilt: k(u, [0.05, 0.95], [90 * D, 0]),
        spin: (1.72 * (1 - u)) / LID,
      };
    }
    const w = wobble(t, 1.42, 0.2, 0.7);
    return { ...flat, tilt: w.tilt, roll: w.roll, y: REST + w.y };
  }
  if (s === "square") {
    if (t < 2.98) {
      return { ...flat, y: k(t, [CUT.square, 2.98], [2.6, REST], inn), tilt: k(t, [2.65, 2.98], [0.35, 0], inn) };
    }
    if (t < 3.85) {
      const w = wobble(t, 2.98, 0.11, 0.42);
      return { ...flat, tilt: w.tilt, roll: w.roll, y: REST + w.y };
    }
    if (t < 6.68) {
      // out of the way while we measure the hole
      return {
        ...flat,
        x: k(t, [3.85, 4.4], [0, 0]),
        y: k(t, [3.85, 4.02, 4.5], [REST, 0.3, THICK / 2 + 0.01]),
        z: k(t, [3.95, 4.42], [0, -2.75]),
      };
    }
    const up = k(t, [6.68, 7.3], [0, 1], Easing.inOut(Easing.cubic));
    const turn = k(t, [7.5, 7.92], [0, 45 * D], Easing.out(Easing.back(1.6)));
    const hover = LID + 0.42 + 0.05 * Math.sin((t - 7.2) * 7) * k(t, [7.2, 7.5], [0, 1]);
    const y0 = THICK / 2 + 0.01 + (hover - THICK / 2) * up;
    if (t < 8.3) {
      const lift = k(t, [8.02, 8.3], [0, 0.22], out);
      return { ...flat, y: y0 + lift, z: -2.75 * (1 - up), tilt: 90 * D * up, turn };
    }
    const f = t - 8.3;
    return { ...flat, y: hover + 0.22 - 8.5 * f * f, tilt: 90 * D, turn: 45 * D };
  }
  // round lid on edge, turning like a wheel over the round hole
  const hoverR = LID + 0.3;
  if (t < 12.42) {
    const n = k(t, [9.75, 11.95], [0, 1], Easing.inOut(Easing.quad));
    return { ...flat, y: hoverR + 0.04 * Math.sin(t * 5), tilt: 90 * D, spin: -n * 2 * Math.PI };
  }
  if (t < 12.62) return { ...flat, y: k(t, [12.42, 12.62], [hoverR, STUCK], inn), tilt: 90 * D };
  if (t < 13.3) {
    const j = Math.exp(-(t - 12.62) * 7) * Math.abs(Math.sin((t - 12.62) * 17));
    return { ...flat, y: STUCK + 0.22 * j, tilt: 90 * D, roll: 0.1 * Math.sin((t - 12.62) * 26) * Math.exp(-(t - 12.62) * 5) };
  }
  if (t < 13.78) {
    const u = (t - 13.3) / 0.48;
    return { ...flat, y: STUCK + (REST - STUCK) * u * u + 0.95 * 4 * u * (1 - u) * 0.75, tilt: 90 * D * (1 - io(u)) };
  }
  const w = wobble(t, 13.78, 0.12, 0.55);
  return { ...flat, tilt: w.tilt, roll: w.roll, y: REST + w.y };
};

export type Mood = { mouth: "smile" | "o" | "flat" | "grin"; lookX: number; lookY: number; lid: number };
export const moodAt = (t: number): Mood => {
  const blink = [1.95, 3.45, 10.3, 11.6].some((b) => t > b && t < b + 0.1) ? 1 : 0;
  if (t < 0.62) return { mouth: "grin", lookX: 0.5, lookY: 0, lid: 0 };
  if (t < 1.42) return { mouth: "o", lookX: 0, lookY: -0.6, lid: 0 };
  if (t < CUT.square) return { mouth: "grin", lookX: 0, lookY: -0.1, lid: blink };
  if (t < 3.85) return { mouth: "smile", lookX: 0, lookY: -0.2, lid: blink };
  if (t < 6.68) return { mouth: "flat", lookX: 0, lookY: -0.9, lid: 0 };
  if (t < 8.02) return { mouth: "flat", lookX: 0, lookY: -0.8, lid: 0 };
  if (t < CUT.round2) return { mouth: "o", lookX: 0, lookY: -0.8, lid: 0 };
  if (t < 12.42) return { mouth: "smile", lookX: 0, lookY: 0, lid: blink };
  if (t < 13.3) return { mouth: "o", lookX: 0, lookY: -0.9, lid: 0 };
  return { mouth: "grin", lookX: 0, lookY: 0, lid: 0 };
};

export const HITS = [
  { t: 1.42, p: 1 },
  { t: 2.98, p: 0.8 },
  { t: 12.62, p: 0.5 },
  { t: 13.78, p: 0.9 },
];
export const cameraAt = (t: number, aspect: number) => {
  const cam = new THREE.PerspectiveCamera(34, aspect, 0.1, 80);
  let p = [0, 0, 0];
  let q = [0, 0, 0];
  if (t < CUT.square) {
    p = [k(t, [0, 2.65], [0.3, 0.3]), k(t, [0, 2.65], [3.1, 4.9]), k(t, [0, 2.65], [9.8, 8.5])];
    q = [k(t, [0, 1.4], [-1.45, 0]), k(t, [0, 1.4, 2.65], [0.55, 0.15, -0.15]), 0];
  } else if (t < CUT.round2) {
    const a = k(t, [3.8, 4.7], [0, 1]);
    const b = k(t, [6.45, 7.25], [0, 1]);
    const top = a * (1 - b);
    p = [-0.7 * (1 - a) + 0.9 * b, 4.6 + 4.9 * top + 0.75 * b, 8.3 - 4.7 * top];
    q = [0, 0.05 + 0.45 * b - 0.6 * k(t, [8.3, 8.9], [0, 1]), 0.15 * top];
    const d = k(t, [8.3, 9.28], [0, 1]);
    p[1] += 1.5 * d;
    p[2] -= 1.3 * d;
  } else {
    p = [k(t, [9.28, 12.3], [-0.45, 0.45]), k(t, [9.28, 12.3, 13.9], [4.3, 4.3, 5]), k(t, [9.28, 12.3, 14.9], [8.8, 8.8, 7.5])];
    q = [0, k(t, [12.3, 13.9], [0.45, 0.0]), 0];
  }
  let sh = 0;
  for (const h of HITS) if (t >= h.t && t < h.t + 0.35) sh += h.p * 0.07 * Math.exp(-(t - h.t) * 11) * Math.cos((t - h.t) * 60);
  cam.position.set(p[0], p[1] + sh, p[2]);
  cam.lookAt(q[0], q[1] + sh, q[2]);
  cam.updateMatrixWorld();
  cam.updateProjectionMatrix();
  return cam;
};
