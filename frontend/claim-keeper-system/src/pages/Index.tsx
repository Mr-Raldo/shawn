import { Link } from "react-router-dom";
import { Button } from "@/components/ui/button";
import Header from "@/components/layout/Header";
import Footer from "@/components/layout/Footer";
import TrustBadge from "@/components/common/TrustBadge";
import StageIndicator, { Stage } from "@/components/common/StageIndicator";
import {
  Shield,
  FileCheck,
  Database,
  Globe,
  Brain,
  Scale,
  ArrowRight,
  CheckCircle2,
  Lock,
  Eye,
  Zap,
  Users,
} from "lucide-react";

const verificationStages: Stage[] = [
  { id: 1, name: "Input", status: "complete" },
  { id: 2, name: "Internal", status: "complete" },
  { id: 3, name: "External", status: "complete" },
  { id: 4, name: "Risk Score", status: "active" },
  { id: 5, name: "AI Check", status: "pending" },
  { id: 6, name: "Decision", status: "pending" },
];

const howItWorksSteps = [
  {
    icon: <FileCheck className="h-6 w-6" />,
    title: "Submit Your Claim",
    description: "Provide the required information about the deceased and your relationship.",
  },
  {
    icon: <Database className="h-6 w-6" />,
    title: "Internal Verification",
    description: "We check contribution records against our internal database.",
  },
  {
    icon: <Globe className="h-6 w-6" />,
    title: "External Validation",
    description: "Claims are verified against national registry systems.",
  },
  {
    icon: <Brain className="h-6 w-6" />,
    title: "AI-Powered Analysis",
    description: "Advanced AI detects potential fraud patterns.",
  },
  {
    icon: <Scale className="h-6 w-6" />,
    title: "Decision Engine",
    description: "Automated decision with human oversight for flagged cases.",
  },
  {
    icon: <Shield className="h-6 w-6" />,
    title: "Secure Payout",
    description: "Approved claims processed with full audit trail.",
  },
];

const securityFeatures = [
  {
    icon: <Lock className="h-5 w-5" />,
    title: "End-to-End Encryption",
    description: "All data is encrypted in transit and at rest using AES-256.",
  },
  {
    icon: <Eye className="h-5 w-5" />,
    title: "Complete Audit Trail",
    description: "Every action is logged for compliance and transparency.",
  },
  {
    icon: <Zap className="h-5 w-5" />,
    title: "Real-Time Fraud Detection",
    description: "AI-powered systems monitor for suspicious patterns 24/7.",
  },
  {
    icon: <Users className="h-5 w-5" />,
    title: "Human Oversight",
    description: "Trained investigators review all flagged claims.",
  },
];

const stats = [
  { value: "99.7%", label: "Verification Accuracy" },
  { value: "< 48h", label: "Average Processing Time" },
  { value: "500K+", label: "Claims Processed" },
  { value: "24/7", label: "System Availability" },
];

const Index = () => {
  return (
    <div className="min-h-screen flex flex-col">
      <Header />

      <main className="flex-1">
        {/* Hero Section */}
        <section className="relative overflow-hidden bg-primary py-20 lg:py-28">
          <div className="absolute inset-0 bg-gradient-to-br from-primary via-primary to-primary/80" />
          <div className="absolute inset-0 opacity-10">
            <div className="absolute top-20 left-10 w-72 h-72 bg-primary-foreground rounded-full blur-3xl" />
            <div className="absolute bottom-10 right-10 w-96 h-96 bg-primary-foreground rounded-full blur-3xl" />
          </div>

          <div className="container relative z-10">
            <div className="max-w-3xl mx-auto text-center">
              <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-primary-foreground/10 text-primary-foreground/90 text-sm font-medium mb-6">
                <Shield className="h-4 w-4" />
                Government-Grade Security
              </div>

              <h1 className="text-4xl md:text-5xl lg:text-6xl font-bold text-primary-foreground mb-6 leading-tight">
                Social Security Deceased Benefit Verification System
              </h1>

              <p className="text-lg md:text-xl text-primary-foreground/80 mb-8 leading-relaxed">
                Secure, transparent, and efficient verification of social security claims.
                Our multi-stage verification process ensures accuracy while preventing fraud.
              </p>

              <div className="flex flex-col sm:flex-row gap-4 justify-center mb-12">
                <Button variant="secondary" size="xl" asChild className="group">
                  <Link to="/submit-claim">
                    Submit a Claim
                    <ArrowRight className="h-5 w-5 ml-2 group-hover:translate-x-1 transition-transform" />
                  </Link>
                </Button>
                <Button
                  variant="outline"
                  size="xl"
                  asChild
                  className="border-primary-foreground/30 text-primary-foreground hover:bg-primary-foreground/10 hover:text-primary-foreground"
                >
                  <Link to="/dashboard">Check Claim Status</Link>
                </Button>
              </div>

              {/* Trust Badges */}
              <div className="flex flex-wrap justify-center gap-4">
                <TrustBadge type="secure" size="sm" />
                <TrustBadge type="encrypted" size="sm" />
                <TrustBadge type="compliant" size="sm" />
              </div>
            </div>
          </div>
        </section>

        {/* Stats Section */}
        <section className="py-12 bg-card border-b border-border">
          <div className="container">
            <div className="grid grid-cols-2 md:grid-cols-4 gap-8">
              {stats.map((stat, index) => (
                <div key={index} className="text-center">
                  <p className="text-3xl md:text-4xl font-bold text-primary">{stat.value}</p>
                  <p className="text-sm text-muted-foreground mt-1">{stat.label}</p>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* Verification Process Preview */}
        <section className="py-16 bg-background">
          <div className="container">
            <div className="max-w-3xl mx-auto text-center mb-12">
              <h2 className="text-3xl font-bold mb-4">Multi-Stage Verification Process</h2>
              <p className="text-muted-foreground">
                Every claim goes through our rigorous 9-stage verification pipeline, combining
                internal checks, external validation, and AI-powered fraud detection.
              </p>
            </div>

            <div className="max-w-4xl mx-auto p-6 rounded-xl bg-card border border-border shadow-gov-card">
              <div className="mb-4">
                <p className="text-sm text-muted-foreground mb-2">Example Claim Progress</p>
              </div>
              <StageIndicator stages={verificationStages} currentStage={4} />
            </div>
          </div>
        </section>

        {/* How It Works */}
        <section className="py-20 bg-muted/30">
          <div className="container">
            <div className="max-w-3xl mx-auto text-center mb-16">
              <h2 className="text-3xl font-bold mb-4">How It Works</h2>
              <p className="text-muted-foreground">
                Our transparent verification process ensures every claim is thoroughly validated
                while maintaining efficiency and security.
              </p>
            </div>

            <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
              {howItWorksSteps.map((step, index) => (
                <div
                  key={index}
                  className="group p-6 rounded-xl bg-card border border-border hover:border-primary/30 hover:shadow-gov-md transition-all duration-200"
                >
                  <div className="flex items-center gap-4 mb-4">
                    <div className="flex h-12 w-12 items-center justify-center rounded-lg bg-primary/10 text-primary group-hover:bg-primary group-hover:text-primary-foreground transition-colors">
                      {step.icon}
                    </div>
                    <span className="text-sm font-medium text-muted-foreground">
                      Step {index + 1}
                    </span>
                  </div>
                  <h3 className="text-lg font-semibold mb-2">{step.title}</h3>
                  <p className="text-muted-foreground text-sm leading-relaxed">
                    {step.description}
                  </p>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* Security Features */}
        <section className="py-20 bg-background">
          <div className="container">
            <div className="grid lg:grid-cols-2 gap-12 items-center">
              <div>
                <h2 className="text-3xl font-bold mb-4">
                  Enterprise-Grade Security & Fraud Prevention
                </h2>
                <p className="text-muted-foreground mb-8 leading-relaxed">
                  Our platform is built with security at its core. We employ multiple layers
                  of protection to ensure the integrity of every claim while preventing
                  fraudulent activities.
                </p>

                <div className="space-y-4">
                  {securityFeatures.map((feature, index) => (
                    <div key={index} className="flex gap-4">
                      <div className="flex-shrink-0 h-10 w-10 rounded-lg bg-success/10 text-success flex items-center justify-center">
                        {feature.icon}
                      </div>
                      <div>
                        <h4 className="font-semibold mb-1">{feature.title}</h4>
                        <p className="text-sm text-muted-foreground">{feature.description}</p>
                      </div>
                    </div>
                  ))}
                </div>
              </div>

              <div className="relative">
                <div className="aspect-square max-w-md mx-auto">
                  <div className="absolute inset-0 bg-gradient-to-br from-primary/10 to-success/10 rounded-3xl" />
                  <div className="absolute inset-4 bg-card rounded-2xl border border-border shadow-gov-lg flex items-center justify-center">
                    <div className="text-center p-8">
                      <Shield className="h-24 w-24 text-primary mx-auto mb-6" />
                      <h3 className="text-2xl font-bold mb-2">Protected by SSDB</h3>
                      <p className="text-muted-foreground">
                        Your data is safe with government-grade security protocols
                      </p>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* CTA Section */}
        <section className="py-20 bg-primary">
          <div className="container">
            <div className="max-w-3xl mx-auto text-center">
              <h2 className="text-3xl md:text-4xl font-bold text-primary-foreground mb-4">
                Ready to Submit Your Claim?
              </h2>
              <p className="text-lg text-primary-foreground/80 mb-8">
                Our secure system is available 24/7. Start your verification process today.
              </p>
              <div className="flex flex-col sm:flex-row gap-4 justify-center">
                <Button variant="secondary" size="xl" asChild>
                  <Link to="/submit-claim">
                    <FileCheck className="h-5 w-5 mr-2" />
                    Submit a Claim
                  </Link>
                </Button>
                <Button
                  variant="outline"
                  size="xl"
                  asChild
                  className="border-primary-foreground/30 text-primary-foreground hover:bg-primary-foreground/10 hover:text-primary-foreground"
                >
                  <Link to="/login">Sign In to Dashboard</Link>
                </Button>
              </div>
            </div>
          </div>
        </section>
      </main>

      <Footer />
    </div>
  );
};

export default Index;
