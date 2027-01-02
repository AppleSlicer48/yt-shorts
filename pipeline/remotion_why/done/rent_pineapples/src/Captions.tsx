import { AbsoluteFill, Easing, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import timeline from "./timeline.json";

type Word = { w: string; t0: number };
type Chunk = { words: Word[]; t0: number; t1: number };
const CHUNKS: Chunk[] = [];
const SPLIT = [[2, 2, 1, 1, 2], [2, 2, 2], [2, 2, 4, 2], [3, 1, 3, 2, 2], [2, 1, 3, 1, 1, 2, 2, 2, 1], [2, 2, 3, 2, 2, 3, 2, 1, 2], [2, 2, 3, 2, 1, 2, 1], [2, 1, 3, 2], [3, 1, 3, 2], [3, 2, 1, 2, 1, 1, 1, 1, 2, 2, 2], [2, 1, 2, 2], [2, 2, 2, 1]];
timeline.s.forEach((s, i) => {
  let j = 0;
  for (const n of SPLIT[i]) {
    const words = s.words.slice(j, j + n);
    j += n;
    if (words.length) CHUNKS.push({ words, t0: words[0].t0, t1: j < s.words.length ? s.words[j].t0 : s.t1 + 0.12 });
  }
});

export const Captions: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const chunk = CHUNKS.find((c) => t >= c.t0 && t < c.t1);
  if (!chunk) return null;
  const active = chunk.words.reduce((a, w, i) => (t >= w.t0 ? i : a), 0);
  return (
    <AbsoluteFill style={{ top: 1290, height: 160, flexDirection: "row", justifyContent: "center", alignItems: "center", gap: 10 }}>
      <div
        style={{
          display: "flex",
          gap: 4,
          scale: interpolate(t, [chunk.t0, chunk.t0 + 0.14], [0.86, 1], { extrapolateRight: "clamp", easing: Easing.out(Easing.back(2.2)) }),
        }}
      >
        {chunk.words.map((w, i) => (
          <span
            key={w.t0}
            style={{
              fontFamily: "Mont",
              fontWeight: 900,
              fontSize: 92,
              lineHeight: 1.1,
              padding: "6px 18px 10px",
              borderRadius: 26,
              color: i === active ? "#141a2b" : "#ffffff",
              backgroundColor: i === active ? "#ffd23c" : "transparent",
              WebkitTextStroke: i === active ? undefined : "18px #141a2b",
              paintOrder: "stroke fill",
            }}
          >
            {w.w}
          </span>
        ))}
      </div>
    </AbsoluteFill>
  );
};
