import RegistryHeader from "./RegistryHeader";
import { BookOpen } from "lucide-react";

interface RegistryLayoutProps {
  children: React.ReactNode;
}

const RegistryLayout = ({ children }: RegistryLayoutProps) => {
  const currentYear = new Date().getFullYear();

  return (
    <div className="registry-theme min-h-screen flex flex-col">
      <RegistryHeader />
      <main className="flex-1">{children}</main>
      {/* Registry Footer */}
      <footer className="bg-primary text-primary-foreground">
        <div className="container py-8">
          <div className="flex flex-col md:flex-row justify-between items-center gap-4">
            <div className="flex items-center gap-2">
              <div className="flex h-8 w-8 items-center justify-center rounded-md bg-primary-foreground/10">
                <BookOpen className="h-4 w-4 text-primary-foreground" />
              </div>
              <span className="text-sm font-semibold">National Civil Registry</span>
            </div>
            <p className="text-sm text-primary-foreground/60">
              &copy; {currentYear} National Civil Registry. Government of Zimbabwe. All rights reserved.
            </p>
            <div className="flex items-center gap-2">
              <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-green-400/20 text-green-200 text-xs font-medium">
                <span className="h-1.5 w-1.5 rounded-full bg-green-400 animate-pulse" />
                System Operational
              </span>
            </div>
          </div>
        </div>
      </footer>
    </div>
  );
};

export default RegistryLayout;
