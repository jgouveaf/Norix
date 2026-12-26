import type { Metadata } from "next";
import "./globals.css";
export const metadata: Metadata = { title: "Nexus 2.0", description: "Assistente local com modelo próprio experimental e agentes em pesos abertos" };
export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) { return <html lang="pt-BR"><body>{children}</body></html>; }
