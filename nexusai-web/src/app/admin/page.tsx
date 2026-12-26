import { redirect } from "next/navigation";
import { currentUser } from "@/lib/auth";
import AdminPanel from "@/components/admin-panel";
export default async function AdminPage() { const user = await currentUser(); if (!user) redirect("/login"); if (!user.isAdmin) redirect("/"); return <AdminPanel />; }
