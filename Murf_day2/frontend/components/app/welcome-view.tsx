// Removed import { Button } from '@/components/livekit/button';
// Removed import Image from 'next/image';

interface WelcomeViewProps {
  startButtonText: string;
  onStartCall: () => void;
}

export const WelcomeView = ({
  startButtonText,
  onStartCall,
  ref,
}: React.ComponentProps<'div'> & WelcomeViewProps) => {
  return (
    <div ref={ref}>
      <section className="bg-background flex flex-col items-center justify-center text-center p-8 rounded-xl shadow-2xl">
        
        {/* --- Sleepy Owl Logo --- */}
        {/* Using a standard <img> tag instead of next/image to resolve compilation error */}
        <img
          src="/images/sleepy_owl_logo.jpg" // Assumes the logo is placed in public/images/
          alt="Sleepy Owl Coffee Logo"
          style={{ width: '180px', height: '180px' }} // Use inline style for dimensions without Image component
          className="mb-6 rounded-full bg-white p-4 shadow-lg"
        />
        {/* ------------------------- */}
        
        <h1 className="text-4xl font-bold text-foreground">Welcome to Sleepy Owl Coffee!</h1>

        <p className="text-foreground max-w-prose pt-1 leading-6 font-medium text-lg mt-2">
          Your AI Barista, Falcon, is ready to take your order.
        </p>

        {/* Using a standard <button> styled with Tailwind instead of imported Button component */}
        <button 
          onClick={onStartCall} 
          className="mt-8 w-64 h-12 font-mono bg-primary-foreground text-primary hover:bg-primary/90 transition duration-300 rounded-lg text-lg font-semibold"
        >
          {startButtonText}
        </button>
      </section>

      <div className="fixed bottom-5 left-0 flex w-full items-center justify-center">
        <p className="text-muted-foreground max-w-prose pt-1 text-xs leading-5 font-normal text-pretty md:text-sm">
          Need help getting set up? Check out the{' '}
          <a
            target="_blank"
            rel="noopener noreferrer"
            href="https://docs.livekit.io/agents/start/voice-ai/"
            className="underline"
          >
            Voice AI quickstart
          </a>
          .
        </p>
      </div>
    </div>
  );
};