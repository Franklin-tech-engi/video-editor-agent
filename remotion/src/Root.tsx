import React from "react";
import { Composition } from "remotion";
import { TitleCard } from "./TitleCard";

// 在这里注册你的所有合成(composition)。
// 每个 = 一个可 render 的模板;defaultProps 可在 Studio 里实时改。
export const RemotionRoot: React.FC = () => {
  return (
    <>
      {/* 竖屏 9:16 标题卡(短视频/Shorts) */}
      <Composition
        id="TitleCard"
        component={TitleCard}
        durationInFrames={90}
        fps={30}
        width={1080}
        height={1920}
        defaultProps={{
          title: "标题写这里",
          subtitle: "副标题 / 一句话",
        }}
      />
    </>
  );
};
