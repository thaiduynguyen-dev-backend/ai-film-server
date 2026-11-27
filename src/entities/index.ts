import { ArkTask, Frame } from "./ark.entity";
import { PromptVersion } from "./prompt.entity";
import { Asset, Clip, Episode, Project } from "./project.entity";
import { User } from "./user.entity";

export const ENTITIES = [User, Project, Episode, Clip, Asset, PromptVersion, ArkTask, Frame];
export { ArkTask, Frame, PromptVersion, Asset, Clip, Episode, Project, User };
