import { Composition } from "remotion";
import { Main } from "./Main";

export const RemotionRoot: React.FC = () => {
  return (
    <Composition
      id="WhyVideo"
      component={Main}
      durationInFrames={1111}
      fps={30}
      width={1080}
      height={1920}
    />
  );
};
