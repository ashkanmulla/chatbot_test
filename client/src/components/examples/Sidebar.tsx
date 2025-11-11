import { useState } from "react";
import Sidebar from "../Sidebar";

export default function SidebarExample() {
  const [isOpen, setIsOpen] = useState(true);
  const conversations = [
    { id: "1", title: "Introduction to Machine Learning", updatedAt: new Date() },
    { id: "2", title: "Python programming basics", updatedAt: new Date() },
    { id: "3", title: "How to build a website", updatedAt: new Date() },
  ];

  return (
    <div className="h-screen flex">
      <Sidebar
        conversations={conversations}
        activeConversationId="1"
        onSelectConversation={(id) => console.log("Selected:", id)}
        onNewChat={() => console.log("New chat")}
        onDeleteConversation={(id) => console.log("Delete:", id)}
        isOpen={isOpen}
        onToggle={() => setIsOpen(!isOpen)}
      />
      <div className="flex-1 bg-white" />
    </div>
  );
}
