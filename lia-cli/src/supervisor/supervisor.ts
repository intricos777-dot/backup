// Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
import { TaskTracker, Task } from './task-tracker.js';

export class LiaSupervisor {
  private tracker = new TaskTracker();

  delegate(project: string, title: string, context: string): Task {
    const task = this.tracker.add(project, title);
    // In production this would call Hermes delegate_task or a subprocess.
    // For now it records the task and returns it for Hermes to execute via tools.
    return task;
  }

  get tracker_inst() { return this.tracker; }
}
