import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import Header from "@/components/layout/Header";
import Footer from "@/components/layout/Footer";
import TrustBadge from "@/components/common/TrustBadge";
import {
  Shield,
  FileCheck,
  AlertCircle,
  CheckCircle2,
  ArrowRight,
  User,
  IdCard,
  Users,
} from "lucide-react";
import { claimsAPI, ApiError } from "@/lib/api";

const relationships = [
  { value: "spouse", label: "Spouse" },
  { value: "child", label: "Child" },
];

const SubmitClaim = () => {
  const navigate = useNavigate();
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [submitError, setSubmitError] = useState<string>("");
  const [errors, setErrors] = useState<Record<string, string>>({});
  const [formData, setFormData] = useState({
    deceasedNationalId: "",
    claimantId: "",
    claimantName: "",
    relationship: "",
  });

  const validateForm = () => {
    const newErrors: Record<string, string> = {};

    if (!formData.deceasedNationalId.trim()) {
      newErrors.deceasedNationalId = "Deceased National ID is required";
    } else if (formData.deceasedNationalId.length < 6) {
      newErrors.deceasedNationalId = "Invalid National ID format";
    }

    if (!formData.claimantId.trim()) {
      newErrors.claimantId = "Your National ID is required";
    } else if (formData.claimantId.length < 6) {
      newErrors.claimantId = "Invalid National ID format";
    }

    if (!formData.claimantName.trim()) {
      newErrors.claimantName = "Your full name is required";
    }

    if (!formData.relationship) {
      newErrors.relationship = "Please select your relationship";
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!validateForm()) return;

    setIsSubmitting(true);
    setSubmitError("");

    try {
      // Submit claim using API
      const response = await claimsAPI.submitClaim({
        deceased_national_id: formData.deceasedNationalId,
        claimant_national_id: formData.claimantId,
        claimant_name: formData.claimantName,
        claimant_relationship: formData.relationship,
      });

      // Navigate to claim details page
      navigate(`/claim/${response.claim_id}`);
    } catch (err) {
      const apiError = err as ApiError | Error;
      const message = apiError instanceof Error 
        ? apiError.message 
        : (apiError as ApiError).message || "Failed to submit claim";
      setSubmitError(message);
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen flex flex-col">
      <Header />

      <main className="flex-1 py-12 bg-muted/30">
        <div className="container max-w-3xl">
          {/* Header */}
          <div className="text-center mb-8">
            <div className="inline-flex items-center justify-center h-16 w-16 rounded-full bg-primary/10 mb-4">
              <FileCheck className="h-8 w-8 text-primary" />
            </div>
            <h1 className="text-3xl font-bold mb-2">Submit a Benefit Claim</h1>
            <p className="text-muted-foreground max-w-xl mx-auto">
              Complete the form below to initiate a deceased benefit claim. All information
              will be verified through our secure multi-stage process.
            </p>
          </div>

          {/* Trust Badges */}
          <div className="flex justify-center gap-4 mb-8">
            <TrustBadge type="secure" size="sm" />
            <TrustBadge type="encrypted" size="sm" />
          </div>

          {/* Form Card */}
          <div className="bg-card rounded-xl border border-border shadow-gov-card p-8">
            <form onSubmit={handleSubmit} className="space-y-6">
              {submitError && (
                <div className="p-4 rounded-md bg-destructive/10 border border-destructive/30 flex items-start gap-3">
                  <AlertCircle className="h-5 w-5 text-destructive flex-shrink-0 mt-0.5" />
                  <div>
                    <p className="text-sm font-medium text-destructive">{submitError}</p>
                  </div>
                </div>
              )}

              {/* Deceased Information Section */}
              <div>
                <h3 className="text-lg font-semibold mb-4 flex items-center gap-2">
                  <IdCard className="h-5 w-5 text-primary" />
                  Deceased Information
                </h3>
                <div className="grid md:grid-cols-1 gap-4">
                  <div className="space-y-2">
                    <Label htmlFor="deceasedNationalId">National ID Number</Label>
                    <Input
                      id="deceasedNationalId"
                      placeholder="Enter deceased's National ID"
                      value={formData.deceasedNationalId}
                      onChange={(e) =>
                        setFormData({ ...formData, deceasedNationalId: e.target.value })
                      }
                      disabled={isSubmitting}
                      className={errors.deceasedNationalId ? "border-destructive" : ""}
                    />
                    {errors.deceasedNationalId && (
                      <p className="text-xs text-destructive flex items-center gap-1">
                        <AlertCircle className="h-3 w-3" />
                        {errors.deceasedNationalId}
                      </p>
                    )}
                  </div>
                </div>
              </div>

              <div className="border-t border-border" />

              {/* Claimant Information Section */}
              <div>
                <h3 className="text-lg font-semibold mb-4 flex items-center gap-2">
                  <User className="h-5 w-5 text-primary" />
                  Your Information
                </h3>
                <div className="grid md:grid-cols-2 gap-4">
                  <div className="space-y-2">
                    <Label htmlFor="claimantName">Your Full Name</Label>
                    <Input
                      id="claimantName"
                      placeholder="Enter your full name"
                      value={formData.claimantName}
                      onChange={(e) =>
                        setFormData({ ...formData, claimantName: e.target.value })
                      }
                      disabled={isSubmitting}
                      className={errors.claimantName ? "border-destructive" : ""}
                    />
                    {errors.claimantName && (
                      <p className="text-xs text-destructive flex items-center gap-1">
                        <AlertCircle className="h-3 w-3" />
                        {errors.claimantName}
                      </p>
                    )}
                  </div>

                  <div className="space-y-2">
                    <Label htmlFor="claimantId">Your National ID Number</Label>
                    <Input
                      id="claimantId"
                      placeholder="Enter your National ID"
                      value={formData.claimantId}
                      onChange={(e) =>
                        setFormData({ ...formData, claimantId: e.target.value })
                      }
                      disabled={isSubmitting}
                      className={errors.claimantId ? "border-destructive" : ""}
                    />
                    {errors.claimantId && (
                      <p className="text-xs text-destructive flex items-center gap-1">
                        <AlertCircle className="h-3 w-3" />
                        {errors.claimantId}
                      </p>
                    )}
                  </div>

                  <div className="space-y-2">
                    <Label htmlFor="relationship">Relationship to Deceased</Label>
                    <Select
                      value={formData.relationship}
                      onValueChange={(value) =>
                        setFormData({ ...formData, relationship: value })
                      }
                      disabled={isSubmitting}
                    >
                      <SelectTrigger
                        className={errors.relationship ? "border-destructive" : ""}
                      >
                        <SelectValue placeholder="Select relationship" />
                      </SelectTrigger>
                      <SelectContent>
                        {relationships.map((rel) => (
                          <SelectItem key={rel.value} value={rel.value}>
                            {rel.label}
                          </SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                    {errors.relationship && (
                      <p className="text-xs text-destructive flex items-center gap-1">
                        <AlertCircle className="h-3 w-3" />
                        {errors.relationship}
                      </p>
                    )}
                  </div>
                </div>
              </div>

              <div className="border-t border-border" />

              {/* Important Notice */}
              <div className="p-4 rounded-lg bg-info/5 border border-info/20">
                <div className="flex gap-3">
                  <Shield className="h-5 w-5 text-info flex-shrink-0 mt-0.5" />
                  <div>
                    <p className="text-sm font-medium text-info">Important Notice</p>
                    <p className="text-xs text-muted-foreground mt-1">
                      Only the <strong>spouse</strong> or <strong>children</strong> of the deceased
                      are eligible to claim deceased benefits. Your relationship must be registered
                      in the Civil Registry against the deceased's record. Providing false
                      information may result in claim rejection and legal action.
                    </p>
                  </div>
                </div>
              </div>

              {/* Submit Button */}
              <div className="flex flex-col sm:flex-row gap-4 pt-4">
                <Button
                  type="submit"
                  variant="gov-primary"
                  size="lg"
                  className="flex-1"
                  disabled={isSubmitting}
                >
                  {isSubmitting ? (
                    "Submitting Claim..."
                  ) : (
                    <>
                      <CheckCircle2 className="h-5 w-5 mr-2" />
                      Submit Claim for Verification
                    </>
                  )}
                </Button>
                <Button type="button" variant="outline" size="lg" asChild>
                  <Link to="/">Cancel</Link>
                </Button>
              </div>
            </form>
          </div>

          {/* Additional Info */}
          <div className="mt-8 text-center">
            <p className="text-sm text-muted-foreground">
              Need help?{" "}
              <a href="#" className="text-primary hover:underline">
                Contact support
              </a>{" "}
              or view our{" "}
              <Link to="/how-it-works" className="text-primary hover:underline">
                verification guide
              </Link>
            </p>
          </div>
        </div>
      </main>

      <Footer />
    </div>
  );
};

export default SubmitClaim;
