import { redirect } from "next/navigation";
import { currentUser } from "@/lib/auth";
import ChatApp from "@/components/chat-app";
export default async function Home() { const user = await currentUser(); if (!user) redirect("/login?next=/app"); return <ChatApp hud initialUser={user} />; }
