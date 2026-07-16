import { Config } from "@remotion/cli/config";

Config.setVideoImageFormat("jpeg");
Config.setOverwriteOutput(true);
// 成片默认写到工程外的 output/
Config.setOutputLocation("../output/remotion-out.mp4");
