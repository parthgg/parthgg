import { Still } from "remotion";
import { MyComposition } from "./Composition";
import { Thumbnail } from "./Thumbnail";
import { H, W } from "./theme";

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <MyComposition />
      <Still id="Thumbnail" component={Thumbnail} width={W} height={H} />
    </>
  );
};
