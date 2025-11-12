import { useState, FormEvent } from "react";
import { useLocation } from "wouter";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { useToast } from "@/hooks/use-toast";
import { LogIn } from "lucide-react";

export default function Login() {
  const [, setLocation] = useLocation();
  const { toast } = useToast();
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [isLoading, setIsLoading] = useState(false);

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setIsLoading(true);

    try {
      const response = await fetch("/api/auth/login", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ username, password }),
      });

      if (response.ok) {
        const data = await response.json();
        
        // Store session ID
        sessionStorage.setItem("isAuthenticated", "true");
        sessionStorage.setItem("username", username);
        sessionStorage.setItem("sessionId", data.sessionId);
        
        toast({
          title: "Welcome back!",
          description: `Logged in as ${username}`,
        });
        
        // Redirect to chat
        setLocation("/");
      } else {
        toast({
          title: "Invalid credentials",
          description: "Please check your username and password",
          variant: "destructive",
        });
      }
    } catch (error) {
      toast({
        title: "Login failed",
        description: "Unable to connect to server",
        variant: "destructive",
      });
    }
    
    setIsLoading(false);
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-white">
      <div className="w-full max-w-md px-8">
        <div className="text-center mb-8">
          <div className="w-12 h-12 bg-[#10A37F] rounded-full mx-auto mb-4 flex items-center justify-center">
            <LogIn className="text-white" size={24} />
          </div>
          <h1 className="text-3xl font-semibold text-[#2F2F2F] mb-2">
            Welcome to PureCSGPT
          </h1>
          <p className="text-[#6B6B6B]">
            Log in to continue your AI-powered conversations
          </p>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label
              htmlFor="username"
              className="block text-sm font-medium text-[#2F2F2F] mb-2"
            >
              Username
            </label>
            <Input
              id="username"
              type="text"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              placeholder="Enter your username"
              className="w-full"
              disabled={isLoading}
              required
              data-testid="input-username"
            />
          </div>

          <div>
            <label
              htmlFor="password"
              className="block text-sm font-medium text-[#2F2F2F] mb-2"
            >
              Password
            </label>
            <Input
              id="password"
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="Enter your password"
              className="w-full"
              disabled={isLoading}
              required
              data-testid="input-password"
            />
          </div>

          <Button
            type="submit"
            className="w-full bg-[#10A37F] hover:bg-[#0D8A6A] text-white"
            disabled={isLoading}
            data-testid="button-login"
          >
            {isLoading ? "Logging in..." : "Log in"}
          </Button>
        </form>

        <div className="mt-6 text-center text-sm text-[#8E8E8E]">
          <p>Demo credentials: askan / askan</p>
        </div>
      </div>
    </div>
  );
}
