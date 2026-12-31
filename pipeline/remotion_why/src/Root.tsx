import { Composition } from "remotion";
import { ManholeSample } from "./ManholeSample";

export const RemotionRoot: React.FC = () => {
  return (
    <Composition
      id="WhyVideo"
      component={ManholeSample}
      durationInFrames={438}
      fps={30}
      width={1080}
      height={1920}
    />
  );
};
