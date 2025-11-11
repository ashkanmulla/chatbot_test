import ChatInputNew from "../ChatInputNew";

export default function ChatInputNewExample() {
  return (
    <div className="w-full">
      <ChatInputNew onSend={(msg) => console.log("Sent:", msg)} />
    </div>
  );
}
