import { ArkTask, Frame } from "./ark.entity";
import { Doc } from "./doc.entity";
import { PromptVersion } from "./prompt.entity";
import { Asset, Clip, Episode, Project } from "./project.entity";
import { SpendLog } from "./spend.entity";
import { User } from "./user.entity";

export const ENTITIES = [User, Project, Episode, Clip, Asset, PromptVersion, ArkTask, Frame, Doc, SpendLog];
export { SpendLog, ArkTask, Doc, Frame, PromptVersion, Asset, Clip, Episode, Project, User };
