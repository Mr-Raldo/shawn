import { useState } from "react";
import { Link } from "react-router-dom";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import Header from "@/components/layout/Header";
import Footer from "@/components/layout/Footer";
import {
  UserPlus,
  AlertCircle,
  CheckCircle2,
  Search,
  IdCard,
  ArrowLeft,
} from "lucide-react";
import { contributorsAPI, ContributorRegistrationResponse, ApiError } from "@/lib/api";

const RegisterContributor = () => {
  const [nationalId, setNationalId] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [submitError, setSubmitError] = useState("");
  const [fieldError, setFieldError] = useState("");
  const [result, setResult] = useState<ContributorRegistrationResponse | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setFieldError("");
    setSubmitError("");
    setResult(null);

    if (!nationalId.trim()) {
      setFieldError("National ID is required");
      return;
    }
    if (nationalId.trim().length < 5) {
      setFieldError("National ID must be at least 5 characters");
      return;
    }

    setIsSubmitting(true);
    try {
      const response = await contributorsAPI.registerContributor(nationalId.trim());
      setResult(response);
      setNationalId("");
    } catch (err) {
      const apiError = err as ApiError | Error;
      if ("status" in apiError) {
        const ae = apiError as ApiError;
        if (ae.status === 404) {
          setSubmitError("Person not found in the Civil Registry. Ensure the National ID is correct and the person is registered.");
        } else if (ae.status === 409) {
          setSubmitError("This person is already registered as a contributor in the Social Security Database.");
        } else {
          setSubmitError(ae.message || "Registration failed. Please try again.");
        }
      } else {
        setSubmitError((apiError as Error).message || "Registration failed.");
      }
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen flex flex-col">
      <Header />

      <main className="flex-1 py-12 bg-muted/30">
        <div className="container max-w-2xl">
          {/* Back link */}
          <Link
            to="/dashboard"
            className="inline-flex items-center gap-1 text-sm text-muted-foreground hover:text-primary mb-6"
          >
            <ArrowLeft className="h-4 w-4" />
            Back to Dashboard
          </Link>

          {/* Page Header */}
          <div className="text-center mb-8">
            <div className="inline-flex items-center justify-center h-16 w-16 rounded-full bg-primary/10 mb-4">
              <UserPlus className="h-8 w-8 text-primary" />
            </div>
            <h1 className="text-3xl font-bold mb-2">Register Contributor</h1>
            <p className="text-muted-foreground max-w-xl mx-auto">
              Add a person from the National Civil Registry to the Social Security Database.
              The person must already exist in the civil registry before they can be registered.
            </p>
          </div>

          {/* Success Result */}
          {result && (
            <div className="mb-6 p-6 rounded-xl border border-green-200 bg-green-50">
              <div className="flex items-start gap-3">
                <CheckCircle2 className="h-6 w-6 text-green-600 flex-shrink-0 mt-0.5" />
                <div className="flex-1">
                  <h3 className="font-semibold text-green-800 text-lg">Registration Successful</h3>
                  <p className="text-sm text-green-700 mt-1">{result.message}</p>
                  <div className="mt-4 grid grid-cols-2 gap-3 text-sm">
                    <div>
                      <span className="text-green-600 font-medium">Name</span>
                      <p className="text-green-900">{result.full_name}</p>
                    </div>
                    <div>
                      <span className="text-green-600 font-medium">National ID</span>
                      <p className="text-green-900">{result.national_id}</p>
                    </div>
                    <div>
                      <span className="text-green-600 font-medium">Contributor ID</span>
                      <p className="text-green-900 font-mono text-xs">{result.contributor_id}</p>
                    </div>
                    <div>
                      <span className="text-green-600 font-medium">SS Record ID</span>
                      <p className="text-green-900 font-mono text-xs">{result.ss_record_id}</p>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* Form Card */}
          <div className="bg-card rounded-xl border border-border shadow-sm p-8">
            <form onSubmit={handleSubmit} className="space-y-6">
              {submitError && (
                <div className="p-4 rounded-md bg-destructive/10 border border-destructive/30 flex items-start gap-3">
                  <AlertCircle className="h-5 w-5 text-destructive flex-shrink-0 mt-0.5" />
                  <p className="text-sm font-medium text-destructive">{submitError}</p>
                </div>
              )}

              <div>
                <h3 className="text-lg font-semibold mb-4 flex items-center gap-2">
                  <IdCard className="h-5 w-5 text-primary" />
                  Citizen Lookup
                </h3>
                <div className="space-y-2">
                  <Label htmlFor="nationalId">National ID Number</Label>
                  <div className="relative">
                    <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
                    <Input
                      id="nationalId"
                      placeholder="Enter the person's National ID"
                      value={nationalId}
                      onChange={(e) => {
                        setNationalId(e.target.value);
                        setFieldError("");
                      }}
                      disabled={isSubmitting}
                      className={`pl-10 ${fieldError ? "border-destructive" : ""}`}
                    />
                  </div>
                  {fieldError && (
                    <p className="text-xs text-destructive flex items-center gap-1">
                      <AlertCircle className="h-3 w-3" />
                      {fieldError}
                    </p>
                  )}
                  <p className="text-xs text-muted-foreground">
                    The system will verify this person exists in the National Civil Registry before adding them.
                  </p>
                </div>
              </div>

              <div className="border-t border-border" />

              {/* Info notice */}
              <div className="p-4 rounded-lg bg-info/5 border border-info/20">
                <div className="flex gap-3">
                  <AlertCircle className="h-5 w-5 text-info flex-shrink-0 mt-0.5" />
                  <div>
                    <p className="text-sm font-medium text-info">How it works</p>
                    <p className="text-xs text-muted-foreground mt-1">
                      The national ID is verified against the Civil Registry (MongoDB). If found,
                      a Social Security record and contributor entry are created in the NSSA database (Supabase).
                    </p>
                  </div>
                </div>
              </div>

              {/* Submit */}
              <div className="flex flex-col sm:flex-row gap-4 pt-2">
                <Button
                  type="submit"
                  variant="gov-primary"
                  size="lg"
                  className="flex-1"
                  disabled={isSubmitting}
                >
                  {isSubmitting ? (
                    "Registering..."
                  ) : (
                    <>
                      <UserPlus className="h-5 w-5 mr-2" />
                      Register Contributor
                    </>
                  )}
                </Button>
                <Button type="button" variant="outline" size="lg" asChild>
                  <Link to="/dashboard">Cancel</Link>
                </Button>
              </div>
            </form>
          </div>
        </div>
      </main>

      <Footer />
    </div>
  );
};

export default RegisterContributor;
