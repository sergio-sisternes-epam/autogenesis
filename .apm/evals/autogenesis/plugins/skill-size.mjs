import { statSync } from "node:fs";
import { join } from "node:path";
import { SkillSizeGrader } from "@microsoft/vally";

class SkillDirectorySizeGrader extends SkillSizeGrader {
  async grade(input) {
    const environment =
      input.stimulus?.environment ?? input.stimulus?.agent_environment;
    const skills = (environment?.skills ?? []).map((path) =>
      statSync(path).isDirectory() ? join(path, "SKILL.md") : path,
    );
    return super.grade({
      ...input,
      stimulus: {
        ...input.stimulus,
        environment: { ...environment, skills },
      },
    });
  }
}

export function registerGraders(registry) {
  registry.register(new SkillDirectorySizeGrader());
}
