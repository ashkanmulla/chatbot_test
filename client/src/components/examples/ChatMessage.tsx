import ChatMessage from "../ChatMessage";

export default function ChatMessageExample() {
  return (
    <div className="w-full">
      <ChatMessage
        role="user"
        content="What is artificial intelligence and how does it work?"
      />
      <ChatMessage
        role="assistant"
        content="Artificial intelligence (AI) refers to computer systems designed to perform tasks that typically require human intelligence. These tasks include learning, reasoning, problem-solving, perception, and language understanding.

AI works through various approaches, but the most common modern method is machine learning, where systems learn from data rather than being explicitly programmed. Neural networks, inspired by the human brain, process information through interconnected layers to recognize patterns and make decisions.

The key components include:
1. Data collection and processing
2. Algorithm selection and training
3. Pattern recognition
4. Decision making and prediction
5. Continuous learning and improvement"
      />
      <ChatMessage
        role="user"
        content="Can you give me a simple example?"
      />
    </div>
  );
}
