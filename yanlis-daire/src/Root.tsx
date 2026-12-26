import { Composition } from "remotion";
import { Bolum1 } from "./Bolum1";
import { FPS, SURE } from "./zaman";

export const Root = () => (
  <Composition id="Bolum1" component={Bolum1} width={1080} height={1920} fps={FPS} durationInFrames={SURE * FPS} />
);
