import ChatMessageNew from "../ChatMessageNew";

export default function ChatMessageNewExample() {
  return (
    <div className="w-full">
      <ChatMessageNew
        role="user"
        content="Explain quantum computing in simple terms"
      />
      <ChatMessageNew
        role="assistant"
        content="Quantum computing is a revolutionary approach to computation that leverages the principles of quantum mechanics. Unlike classical computers that use bits (0 or 1), quantum computers use quantum bits or 'qubits' that can exist in multiple states simultaneously through a property called superposition.

Think of it like this: a classical bit is like a coin that's either heads or tails, while a qubit is like a coin that's spinning in the air - it's both heads and tails at the same time until you look at it.

This allows quantum computers to process vast amounts of information in parallel, making them potentially much faster for certain types of problems."
      />
    </div>
  );
}
