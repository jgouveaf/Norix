import { redirect } from "next/navigation";
import { currentUser } from "@/lib/auth";
import TaskPanel from "@/components/task-panel";

export default async function TasksPage() {
  const user = await currentUser();
  if (!user) redirect("/login");
  if (!user.isAdmin) redirect("/");
  return <TaskPanel />;
}
