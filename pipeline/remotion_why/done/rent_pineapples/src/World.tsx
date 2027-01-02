import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { useLayoutEffect, useMemo } from "react";
import { random, useCurrentFrame, useVideoConfig } from "remotion";
import * as THREE from "three";
import { RoomEnvironment } from "three/examples/jsm/environments/RoomEnvironment.js";
import { cameraAt, SHOTS, shotAt } from "./shots";

const Rig: React.FC<{ t: number }> = ({ t }) => {
  const { camera, scene, gl } = useThree();
  const env = useMemo(() => {
    const p = new THREE.PMREMGenerator(gl);
    const e = p.fromScene(new RoomEnvironment(), 0.04).texture;
    p.dispose();
    return e;
  }, [gl]);
  useLayoutEffect(() => {
    const c = cameraAt(t);
    const m = camera as THREE.PerspectiveCamera;
    m.copy(c);
    m.updateMatrixWorld();
  }, [camera, t]);
  const L = SHOTS[shotAt(t)].light;
  useLayoutEffect(() => {
    scene.background = new THREE.Color(L.bg);
    scene.fog = L.fog ? new THREE.Fog(L.bg, L.fog[0], L.fog[1]) : null;
    scene.environment = env;
    scene.environmentIntensity = 0.3;
    gl.toneMapping = THREE.NoToneMapping;
  }, [scene, gl, L, env]);
  return null;
};
void random;
export const World: React.FC = () => {
  const frame = useCurrentFrame();
  const { width, height, fps } = useVideoConfig();
  const t = frame / fps;
  const i = shotAt(t);
  const { Scene, light: L } = SHOTS[i];
  return (
    <ThreeCanvas width={width} height={height} shadows="soft" gl={{ antialias: true }}>
      <Rig t={t} />
      <hemisphereLight args={[L.sky ?? "#ffffff", L.ground ?? "#d8cdbd", (L.hemi ?? 1.75) * 0.8]} />
      <directionalLight
        position={L.sun ?? [-4, 9, 7]}
        intensity={(L.si ?? 2.3) * 0.9}
        color={L.sc ?? "#fff3dc"}
        castShadow
        shadow-mapSize={[2048, 2048]}
        shadow-camera-left={-8}
        shadow-camera-right={8}
        shadow-camera-top={8}
        shadow-camera-bottom={-8}
        shadow-camera-far={30}
        shadow-bias={-0.0006}
        shadow-normalBias={0.025}
        shadow-radius={5}
      />
      <group key={L.key}>
        <Scene t={t} />
      </group>
    </ThreeCanvas>
  );
};
