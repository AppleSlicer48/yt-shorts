import { loadFont } from "@remotion/fonts";
import { AbsoluteFill, staticFile } from "remotion";
import { Captions } from "./Captions";
import { Measurements } from "./Measurements";
import { World } from "./World";

loadFont({ family: "Mont", url: staticFile("Montserrat.ttf"), weight: "100 900" });

export const ManholeSample: React.FC = () => {
  return (
    <AbsoluteFill style={{ backgroundColor: "#bfe6f5" }}>
      <World />
      <Measurements />
      <Captions />
    </AbsoluteFill>
  );
};
