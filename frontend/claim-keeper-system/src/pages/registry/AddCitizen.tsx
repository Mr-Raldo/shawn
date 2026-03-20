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
import RegistryLayout from "@/components/layout/RegistryLayout";
import {
  UserPlus,
  AlertCircle,
  CheckCircle2,
  ArrowLeft,
  IdCard,
  User,
  MapPin,
  Heart,
  Users,
  Plus,
  Trash2,
} from "lucide-react";
import { registryAPI, ApiError, ChildInfo } from "@/lib/api";

interface ChildForm {
  national_id: string;
  full_name: string;
  date_of_birth: string;
}

const emptyChild = (): ChildForm => ({
  national_id: "",
  full_name: "",
  date_of_birth: "",
});

const AddCitizen = () => {
  const navigate = useNavigate();
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [submitError, setSubmitError] = useState("");
  const [errors, setErrors] = useState<Record<string, string>>({});

  const [formData, setFormData] = useState({
    national_id: "",
    full_name: "",
    date_of_birth: "",
    gender: "",
    place_of_birth: "",
    address: "",
    phone_number: "",
    marital_status: "",
  });

  const [spouse, setSpouse] = useState({
    national_id: "",
    full_name: "",
    date_of_birth: "",
    suffix: "",
  });

  const [children, setChildren] = useState<ChildForm[]>([]);

  const updateField = (field: string, value: string) => {
    setFormData((prev) => ({ ...prev, [field]: value }));
    if (errors[field]) setErrors((prev) => { const n = { ...prev }; delete n[field]; return n; });
  };

  const updateSpouse = (field: string, value: string) => {
    setSpouse((prev) => ({ ...prev, [field]: value }));
    const key = `spouse_${field}`;
    if (errors[key]) setErrors((prev) => { const n = { ...prev }; delete n[key]; return n; });
  };

  const addChild = () => setChildren((prev) => [...prev, emptyChild()]);

  const updateChild = (index: number, field: keyof ChildForm, value: string) => {
    setChildren((prev) => prev.map((c, i) => i === index ? { ...c, [field]: value } : c));
    const key = `child_${index}_${field}`;
    if (errors[key]) setErrors((prev) => { const n = { ...prev }; delete n[key]; return n; });
  };

  const removeChild = (index: number) =>
    setChildren((prev) => prev.filter((_, i) => i !== index));

  const isMarried = formData.marital_status === "married";

  const validateForm = () => {
    const newErrors: Record<string, string> = {};

    if (!formData.national_id.trim())
      newErrors.national_id = "National ID is required";
    else if (formData.national_id.trim().length < 5)
      newErrors.national_id = "National ID must be at least 5 characters";

    if (!formData.full_name.trim())
      newErrors.full_name = "Full name is required";

    if (!formData.date_of_birth)
      newErrors.date_of_birth = "Date of birth is required";

    if (isMarried) {
      if (!spouse.national_id.trim())
        newErrors.spouse_national_id = "Spouse National ID is required";
      if (!spouse.full_name.trim())
        newErrors.spouse_full_name = "Spouse full name is required";
    }

    children.forEach((child, i) => {
      if (!child.national_id.trim())
        newErrors[`child_${i}_national_id`] = "National ID is required";
      if (!child.full_name.trim())
        newErrors[`child_${i}_full_name`] = "Full name is required";
    });

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSubmitError("");
    if (!validateForm()) return;

    setIsSubmitting(true);
    try {
      const payload: any = {
        national_id: formData.national_id.trim(),
        full_name: formData.full_name.trim(),
        date_of_birth: formData.date_of_birth,
      };
      if (formData.gender) payload.gender = formData.gender;
      if (formData.place_of_birth.trim()) payload.place_of_birth = formData.place_of_birth.trim();
      if (formData.address.trim()) payload.address = formData.address.trim();
      if (formData.phone_number.trim()) payload.phone_number = formData.phone_number.trim();
      if (formData.marital_status) payload.marital_status = formData.marital_status;

      if (isMarried && spouse.national_id.trim()) {
        payload.spouse = {
          national_id: spouse.national_id.trim(),
          full_name: spouse.full_name.trim(),
          ...(spouse.date_of_birth ? { date_of_birth: spouse.date_of_birth } : {}),
          ...(spouse.suffix.trim() ? { suffix: spouse.suffix.trim() } : {}),
        };
      }

      if (children.length > 0) {
        payload.children = children.map((c) => ({
          national_id: c.national_id.trim(),
          full_name: c.full_name.trim(),
          ...(c.date_of_birth ? { date_of_birth: c.date_of_birth } : {}),
        }));
      }

      await registryAPI.createCitizen(payload);
      navigate(`/registry/citizen/${formData.national_id.trim()}`);
    } catch (err) {
      const apiErr = err as ApiError | Error;
      if ("status" in apiErr && (apiErr as ApiError).status === 409) {
        setSubmitError("A citizen with this National ID already exists.");
      } else {
        setSubmitError("message" in apiErr ? apiErr.message : "Failed to add citizen");
      }
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <RegistryLayout>
      <div className="py-8 bg-muted/30">
        <div className="container max-w-3xl">
          <Link
            to="/registry"
            className="inline-flex items-center gap-1 text-sm text-muted-foreground hover:text-primary mb-6"
          >
            <ArrowLeft className="h-4 w-4" />
            Back to Dashboard
          </Link>

          <div className="text-center mb-8">
            <div className="inline-flex items-center justify-center h-16 w-16 rounded-full bg-primary/10 mb-4">
              <UserPlus className="h-8 w-8 text-primary" />
            </div>
            <h1 className="text-3xl font-bold mb-2">Add New Citizen</h1>
            <p className="text-muted-foreground max-w-xl mx-auto">
              Register a new citizen in the National Civil Registry database.
            </p>
          </div>

          <div className="bg-card rounded-xl border border-border shadow-sm p-8">
            <form onSubmit={handleSubmit} className="space-y-6">
              {submitError && (
                <div className="p-4 rounded-md bg-destructive/10 border border-destructive/30 flex items-start gap-3">
                  <AlertCircle className="h-5 w-5 text-destructive flex-shrink-0 mt-0.5" />
                  <p className="text-sm font-medium text-destructive">{submitError}</p>
                </div>
              )}

              {/* ── Identity ── */}
              <div>
                <h3 className="text-lg font-semibold mb-4 flex items-center gap-2">
                  <IdCard className="h-5 w-5 text-primary" />
                  Identity Information
                </h3>
                <div className="grid md:grid-cols-2 gap-4">
                  <div className="space-y-2">
                    <Label htmlFor="national_id">National ID Number *</Label>
                    <Input
                      id="national_id"
                      placeholder="e.g. 1234567890"
                      value={formData.national_id}
                      onChange={(e) => updateField("national_id", e.target.value)}
                      disabled={isSubmitting}
                      className={errors.national_id ? "border-destructive" : ""}
                    />
                    {errors.national_id && (
                      <p className="text-xs text-destructive flex items-center gap-1">
                        <AlertCircle className="h-3 w-3" />{errors.national_id}
                      </p>
                    )}
                  </div>
                  <div className="space-y-2">
                    <Label htmlFor="full_name">Full Legal Name *</Label>
                    <Input
                      id="full_name"
                      placeholder="e.g. John Moyo"
                      value={formData.full_name}
                      onChange={(e) => updateField("full_name", e.target.value)}
                      disabled={isSubmitting}
                      className={errors.full_name ? "border-destructive" : ""}
                    />
                    {errors.full_name && (
                      <p className="text-xs text-destructive flex items-center gap-1">
                        <AlertCircle className="h-3 w-3" />{errors.full_name}
                      </p>
                    )}
                  </div>
                </div>
              </div>

              <div className="border-t border-border" />

              {/* ── Personal Details ── */}
              <div>
                <h3 className="text-lg font-semibold mb-4 flex items-center gap-2">
                  <User className="h-5 w-5 text-primary" />
                  Personal Details
                </h3>
                <div className="grid md:grid-cols-2 gap-4">
                  <div className="space-y-2">
                    <Label htmlFor="date_of_birth">Date of Birth *</Label>
                    <Input
                      id="date_of_birth"
                      type="date"
                      value={formData.date_of_birth}
                      onChange={(e) => updateField("date_of_birth", e.target.value)}
                      disabled={isSubmitting}
                      className={errors.date_of_birth ? "border-destructive" : ""}
                    />
                    {errors.date_of_birth && (
                      <p className="text-xs text-destructive flex items-center gap-1">
                        <AlertCircle className="h-3 w-3" />{errors.date_of_birth}
                      </p>
                    )}
                  </div>
                  <div className="space-y-2">
                    <Label htmlFor="gender">Gender</Label>
                    <Select
                      value={formData.gender}
                      onValueChange={(v) => updateField("gender", v)}
                      disabled={isSubmitting}
                    >
                      <SelectTrigger><SelectValue placeholder="Select gender" /></SelectTrigger>
                      <SelectContent>
                        <SelectItem value="Male">Male</SelectItem>
                        <SelectItem value="Female">Female</SelectItem>
                        <SelectItem value="Other">Other</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>
                  <div className="space-y-2">
                    <Label htmlFor="marital_status">Marital Status</Label>
                    <Select
                      value={formData.marital_status}
                      onValueChange={(v) => {
                        updateField("marital_status", v);
                        if (v !== "married") setSpouse({ national_id: "", full_name: "", date_of_birth: "", suffix: "" });
                      }}
                      disabled={isSubmitting}
                    >
                      <SelectTrigger><SelectValue placeholder="Select status" /></SelectTrigger>
                      <SelectContent>
                        <SelectItem value="single">Single</SelectItem>
                        <SelectItem value="married">Married</SelectItem>
                        <SelectItem value="widowed">Widowed</SelectItem>
                        <SelectItem value="divorced">Divorced</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>
                </div>
              </div>

              <div className="border-t border-border" />

              {/* ── Contact & Location ── */}
              <div>
                <h3 className="text-lg font-semibold mb-4 flex items-center gap-2">
                  <MapPin className="h-5 w-5 text-primary" />
                  Contact & Location
                </h3>
                <div className="grid md:grid-cols-2 gap-4">
                  <div className="space-y-2">
                    <Label htmlFor="place_of_birth">Place of Birth</Label>
                    <Input
                      id="place_of_birth"
                      placeholder="e.g. Harare"
                      value={formData.place_of_birth}
                      onChange={(e) => updateField("place_of_birth", e.target.value)}
                      disabled={isSubmitting}
                    />
                  </div>
                  <div className="space-y-2">
                    <Label htmlFor="phone_number">Phone Number</Label>
                    <Input
                      id="phone_number"
                      placeholder="e.g. +263 77 123 4567"
                      value={formData.phone_number}
                      onChange={(e) => updateField("phone_number", e.target.value)}
                      disabled={isSubmitting}
                    />
                  </div>
                  <div className="space-y-2 md:col-span-2">
                    <Label htmlFor="address">Address</Label>
                    <Input
                      id="address"
                      placeholder="Full address"
                      value={formData.address}
                      onChange={(e) => updateField("address", e.target.value)}
                      disabled={isSubmitting}
                    />
                  </div>
                </div>
              </div>

              {/* ── Spouse Section (only if married) ── */}
              {isMarried && (
                <>
                  <div className="border-t border-border" />
                  <div>
                    <h3 className="text-lg font-semibold mb-4 flex items-center gap-2">
                      <Heart className="h-5 w-5 text-primary" />
                      Spouse Details
                    </h3>
                    <div className="grid md:grid-cols-2 gap-4">
                      <div className="space-y-2">
                        <Label>Spouse National ID *</Label>
                        <Input
                          placeholder="e.g. 9876543210"
                          value={spouse.national_id}
                          onChange={(e) => updateSpouse("national_id", e.target.value)}
                          disabled={isSubmitting}
                          className={errors.spouse_national_id ? "border-destructive" : ""}
                        />
                        {errors.spouse_national_id && (
                          <p className="text-xs text-destructive flex items-center gap-1">
                            <AlertCircle className="h-3 w-3" />{errors.spouse_national_id}
                          </p>
                        )}
                      </div>
                      <div className="space-y-2">
                        <Label>Spouse Full Name *</Label>
                        <Input
                          placeholder="e.g. Jane Moyo"
                          value={spouse.full_name}
                          onChange={(e) => updateSpouse("full_name", e.target.value)}
                          disabled={isSubmitting}
                          className={errors.spouse_full_name ? "border-destructive" : ""}
                        />
                        {errors.spouse_full_name && (
                          <p className="text-xs text-destructive flex items-center gap-1">
                            <AlertCircle className="h-3 w-3" />{errors.spouse_full_name}
                          </p>
                        )}
                      </div>
                      <div className="space-y-2">
                        <Label>Spouse Date of Birth</Label>
                        <Input
                          type="date"
                          value={spouse.date_of_birth}
                          onChange={(e) => updateSpouse("date_of_birth", e.target.value)}
                          disabled={isSubmitting}
                        />
                      </div>
                      <div className="space-y-2">
                        <Label>Suffix</Label>
                        <Input
                          placeholder="e.g. Jr., Sr., II"
                          value={spouse.suffix}
                          onChange={(e) => updateSpouse("suffix", e.target.value)}
                          disabled={isSubmitting}
                        />
                      </div>
                    </div>
                  </div>
                </>
              )}

              {/* ── Children Section ── */}
              <div className="border-t border-border" />
              <div>
                <div className="flex items-center justify-between mb-4">
                  <h3 className="text-lg font-semibold flex items-center gap-2">
                    <Users className="h-5 w-5 text-primary" />
                    Children
                    {children.length > 0 && (
                      <span className="text-sm font-normal text-muted-foreground">
                        ({children.length})
                      </span>
                    )}
                  </h3>
                  <Button
                    type="button"
                    variant="outline"
                    size="sm"
                    onClick={addChild}
                    disabled={isSubmitting}
                    className="gap-1"
                  >
                    <Plus className="h-4 w-4" />
                    Add Child
                  </Button>
                </div>

                {children.length === 0 && (
                  <p className="text-sm text-muted-foreground text-center py-4 border border-dashed border-border rounded-lg">
                    No children added. Click "Add Child" if applicable.
                  </p>
                )}

                <div className="space-y-4">
                  {children.map((child, i) => (
                    <div
                      key={i}
                      className="p-4 border border-border rounded-lg bg-muted/20 relative"
                    >
                      <div className="flex items-center justify-between mb-3">
                        <span className="text-sm font-medium text-muted-foreground">
                          Child {i + 1}
                        </span>
                        <Button
                          type="button"
                          variant="ghost"
                          size="sm"
                          onClick={() => removeChild(i)}
                          disabled={isSubmitting}
                          className="h-7 w-7 p-0 text-destructive hover:text-destructive"
                        >
                          <Trash2 className="h-4 w-4" />
                        </Button>
                      </div>
                      <div className="grid md:grid-cols-3 gap-3">
                        <div className="space-y-1">
                          <Label className="text-xs">National ID *</Label>
                          <Input
                            placeholder="National ID"
                            value={child.national_id}
                            onChange={(e) => updateChild(i, "national_id", e.target.value)}
                            disabled={isSubmitting}
                            className={`h-8 text-sm ${errors[`child_${i}_national_id`] ? "border-destructive" : ""}`}
                          />
                          {errors[`child_${i}_national_id`] && (
                            <p className="text-xs text-destructive">{errors[`child_${i}_national_id`]}</p>
                          )}
                        </div>
                        <div className="space-y-1">
                          <Label className="text-xs">Full Name *</Label>
                          <Input
                            placeholder="Full name"
                            value={child.full_name}
                            onChange={(e) => updateChild(i, "full_name", e.target.value)}
                            disabled={isSubmitting}
                            className={`h-8 text-sm ${errors[`child_${i}_full_name`] ? "border-destructive" : ""}`}
                          />
                          {errors[`child_${i}_full_name`] && (
                            <p className="text-xs text-destructive">{errors[`child_${i}_full_name`]}</p>
                          )}
                        </div>
                        <div className="space-y-1">
                          <Label className="text-xs">Date of Birth</Label>
                          <Input
                            type="date"
                            value={child.date_of_birth}
                            onChange={(e) => updateChild(i, "date_of_birth", e.target.value)}
                            disabled={isSubmitting}
                            className="h-8 text-sm"
                          />
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>

              <div className="border-t border-border" />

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
                    "Adding Citizen..."
                  ) : (
                    <>
                      <CheckCircle2 className="h-5 w-5 mr-2" />
                      Add Citizen to Registry
                    </>
                  )}
                </Button>
                <Button type="button" variant="outline" size="lg" asChild>
                  <Link to="/registry">Cancel</Link>
                </Button>
              </div>
            </form>
          </div>
        </div>
      </div>
    </RegistryLayout>
  );
};

export default AddCitizen;
