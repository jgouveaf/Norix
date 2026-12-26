import { redirect } from "next/navigation";
import { currentUser } from "@/lib/auth";
import AdminPanel from "@/components/admin-panel";
import Overview from "./overview";
export default async function AdminPage() { const user = await currentUser(); if (!user) redirect("/login"); if (!user.isAdmin) redirect("/"); return <AdminPanel><Overview /></AdminPanel>; }
