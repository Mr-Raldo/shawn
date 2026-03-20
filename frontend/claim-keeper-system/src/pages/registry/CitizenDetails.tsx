import { useState, useEffect } from "react";
import { Link, useParams, useNavigate } from "react-router-dom";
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
  ArrowLeft,
  User,
  IdCard,
  MapPin,
  Calendar,
  Heart,
  HeartOff,
  Pencil,
  Trash2,
  AlertCircle,
  CheckCircle2,
  Skull,
  Save,
  X,
} from "lucide-react";
import { registryAPI, CitizenResponse, ApiError } from "@/lib/api";

const CitizenDetails = () => {
  const { nationalId } = useParams<{ nationalId: string }>();
  const navigate = useNavigate();
  const [citizen, setCitizen] = useState<CitizenResponse | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState("");

  // Edit mode
  const [isEditing, setIsEditing] = useState(false);
  const [editData, setEditData] = useState<any>({});
  const [isSaving, setIsSaving] = useState(false);
  const [saveError, setSaveError] = useState("");
  const [saveSuccess, setSaveSuccess] = useState("");

  // Record death modal
  const [showDeathForm, setShowDeathForm] = useState(false);
  const [deathDate, setDeathDate] = useState("");
  const [causeOfDeath, setCauseOfDeath] = useState("");

  // Delete confirm
  const [showDeleteConfirm, setShowDeleteConfirm] = useState(false);
  const [isDeleting, setIsDeleting] = useState(false);

  const fetchCitizen = async () => {
    if (!nationalId) return;
    setIsLoading(true);
    setError("");
    try {
      const data = await registryAPI.getCitizen(nationalId);
      setCitizen(data);
      setEditData({
        full_name: data.full_name,
        gender: data.gender || "",
        place_of_birth: data.place_of_birth || "",
        address: data.address || "",
        phone_number: data.phone_number || "",
      });
    } catch (err) {
      const apiErr = err as ApiError | Error;
      if ("status" in apiErr && (apiErr as ApiError).status === 404) {
        setError("Citizen not found.");
      } else {
        setError("message" in apiErr ? apiErr.message : "Failed to load citizen");
      }
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchCitizen();
  }, [nationalId]);

  const handleSaveEdit = async () => {
    setIsSaving(true);
    setSaveError("");
    setSaveSuccess("");
    try {
      const updated = await registryAPI.updateCitizen(nationalId!, editData);
      setCitizen(updated);
      setIsEditing(false);
      setSaveSuccess("Citizen record updated successfully.");
      setTimeout(() => setSaveSuccess(""), 3000);
    } catch (err) {
      const apiErr = err as ApiError | Error;
      setSaveError("message" in apiErr ? apiErr.message : "Failed to update citizen");
    } finally {
      setIsSaving(false);
    }
  };

  const handleRecordDeath = async () => {
    if (!deathDate) return;
    setIsSaving(true);
    setSaveError("");
    try {
      const payload: any = {
        is_deceased: true,
        date_of_death: deathDate,
      };
      if (causeOfDeath.trim()) payload.cause_of_death = causeOfDeath.trim();
      const updated = await registryAPI.updateCitizen(nationalId!, payload);
      setCitizen(updated);
      setShowDeathForm(false);
      setDeathDate("");
      setCauseOfDeath("");
      setSaveSuccess("Death recorded successfully.");
      setTimeout(() => setSaveSuccess(""), 3000);
    } catch (err) {
      const apiErr = err as ApiError | Error;
      setSaveError("message" in apiErr ? apiErr.message : "Failed to record death");
    } finally {
      setIsSaving(false);
    }
  };

  const handleDelete = async () => {
    setIsDeleting(true);
    try {
      await registryAPI.deleteCitizen(nationalId!);
      navigate("/registry");
    } catch (err) {
      const apiErr = err as ApiError | Error;
      setSaveError("message" in apiErr ? apiErr.message : "Failed to delete citizen");
      setShowDeleteConfirm(false);
    } finally {
      setIsDeleting(false);
    }
  };

  if (isLoading) {
    return (
      <RegistryLayout>
        <div className="py-12 text-center text-muted-foreground">Loading citizen details...</div>
      </RegistryLayout>
    );
  }

  if (error || !citizen) {
    return (
      <RegistryLayout>
        <div className="py-12">
          <div className="container max-w-2xl text-center">
            <AlertCircle className="h-12 w-12 text-destructive mx-auto mb-4" />
            <h2 className="text-xl font-semibold mb-2">Error</h2>
            <p className="text-muted-foreground mb-4">{error || "Citizen not found"}</p>
            <Button variant="outline" asChild>
              <Link to="/registry">Back to Dashboard</Link>
            </Button>
          </div>
        </div>
      </RegistryLayout>
    );
  }

  return (
    <RegistryLayout>
      <div className="py-8 bg-muted/30">
        <div className="container max-w-4xl">
          {/* Back link */}
          <Link
            to="/registry"
            className="inline-flex items-center gap-1 text-sm text-muted-foreground hover:text-primary mb-6"
          >
            <ArrowLeft className="h-4 w-4" />
            Back to Dashboard
          </Link>

          {/* Success/Error banners */}
          {saveSuccess && (
            <div className="mb-4 p-4 rounded-md bg-green-50 border border-green-200 flex items-center gap-2 text-sm text-green-700">
              <CheckCircle2 className="h-4 w-4" />
              {saveSuccess}
            </div>
          )}
          {saveError && (
            <div className="mb-4 p-4 rounded-md bg-destructive/10 border border-destructive/30 flex items-center gap-2 text-sm text-destructive">
              <AlertCircle className="h-4 w-4" />
              {saveError}
            </div>
          )}

          {/* Header card */}
          <div className="bg-card rounded-xl border border-border shadow-sm p-6 mb-6">
            <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
              <div className="flex items-center gap-4">
                <div className="h-16 w-16 rounded-full bg-primary/10 flex items-center justify-center">
                  <User className="h-8 w-8 text-primary" />
                </div>
                <div>
                  <h1 className="text-2xl font-bold">{citizen.full_name}</h1>
                  <p className="text-muted-foreground font-mono text-sm">{citizen.national_id}</p>
                </div>
              </div>
              <div className="flex items-center gap-2">
                {citizen.is_deceased ? (
                  <span className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full bg-gray-100 text-gray-600 text-sm font-medium">
                    <HeartOff className="h-4 w-4" />
                    Deceased
                  </span>
                ) : (
                  <span className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full bg-green-50 text-green-700 text-sm font-medium">
                    <Heart className="h-4 w-4" />
                    Alive
                  </span>
                )}
              </div>
            </div>
          </div>

          {/* Details / Edit form */}
          <div className="bg-card rounded-xl border border-border shadow-sm p-6 mb-6">
            <div className="flex items-center justify-between mb-6">
              <h2 className="text-lg font-semibold flex items-center gap-2">
                <IdCard className="h-5 w-5 text-primary" />
                Citizen Details
              </h2>
              {!isEditing && (
                <Button variant="outline" size="sm" onClick={() => setIsEditing(true)}>
                  <Pencil className="h-4 w-4 mr-1" />
                  Edit
                </Button>
              )}
            </div>

            {isEditing ? (
              <div className="space-y-4">
                <div className="grid md:grid-cols-2 gap-4">
                  <div className="space-y-2">
                    <Label>Full Name</Label>
                    <Input
                      value={editData.full_name}
                      onChange={(e) => setEditData({ ...editData, full_name: e.target.value })}
                    />
                  </div>
                  <div className="space-y-2">
                    <Label>Gender</Label>
                    <Select
                      value={editData.gender}
                      onValueChange={(v) => setEditData({ ...editData, gender: v })}
                    >
                      <SelectTrigger>
                        <SelectValue placeholder="Select gender" />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="Male">Male</SelectItem>
                        <SelectItem value="Female">Female</SelectItem>
                        <SelectItem value="Other">Other</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>
                  <div className="space-y-2">
                    <Label>Place of Birth</Label>
                    <Input
                      value={editData.place_of_birth}
                      onChange={(e) => setEditData({ ...editData, place_of_birth: e.target.value })}
                    />
                  </div>
                  <div className="space-y-2">
                    <Label>Phone Number</Label>
                    <Input
                      value={editData.phone_number}
                      onChange={(e) => setEditData({ ...editData, phone_number: e.target.value })}
                    />
                  </div>
                  <div className="space-y-2 md:col-span-2">
                    <Label>Address</Label>
                    <Input
                      value={editData.address}
                      onChange={(e) => setEditData({ ...editData, address: e.target.value })}
                    />
                  </div>
                </div>
                <div className="flex gap-2 pt-2">
                  <Button variant="gov-primary" onClick={handleSaveEdit} disabled={isSaving}>
                    <Save className="h-4 w-4 mr-1" />
                    {isSaving ? "Saving..." : "Save Changes"}
                  </Button>
                  <Button variant="outline" onClick={() => setIsEditing(false)} disabled={isSaving}>
                    <X className="h-4 w-4 mr-1" />
                    Cancel
                  </Button>
                </div>
              </div>
            ) : (
              <div className="grid md:grid-cols-2 gap-y-4 gap-x-8">
                <DetailRow icon={<IdCard className="h-4 w-4" />} label="National ID" value={citizen.national_id} />
                <DetailRow icon={<User className="h-4 w-4" />} label="Full Name" value={citizen.full_name} />
                <DetailRow icon={<Calendar className="h-4 w-4" />} label="Date of Birth" value={citizen.date_of_birth} />
                <DetailRow icon={<User className="h-4 w-4" />} label="Gender" value={citizen.gender || "-"} />
                <DetailRow icon={<MapPin className="h-4 w-4" />} label="Place of Birth" value={citizen.place_of_birth || "-"} />
                <DetailRow icon={<MapPin className="h-4 w-4" />} label="Address" value={citizen.address || "-"} />
                <DetailRow icon={<User className="h-4 w-4" />} label="Phone" value={citizen.phone_number || "-"} />
                {citizen.is_deceased && (
                  <>
                    <DetailRow icon={<Calendar className="h-4 w-4" />} label="Date of Death" value={citizen.date_of_death || "-"} />
                    <DetailRow icon={<Skull className="h-4 w-4" />} label="Cause of Death" value={citizen.cause_of_death || "-"} />
                  </>
                )}
              </div>
            )}
          </div>

          {/* Actions */}
          <div className="bg-card rounded-xl border border-border shadow-sm p-6">
            <h2 className="text-lg font-semibold mb-4">Actions</h2>
            <div className="flex flex-wrap gap-3">
              {!citizen.is_deceased && (
                <Button
                  variant="outline"
                  onClick={() => setShowDeathForm(!showDeathForm)}
                  className="border-gray-400 text-gray-700 hover:bg-gray-100"
                >
                  <Skull className="h-4 w-4 mr-2" />
                  Record Death
                </Button>
              )}
              <Button
                variant="outline"
                onClick={() => setShowDeleteConfirm(!showDeleteConfirm)}
                className="border-destructive/50 text-destructive hover:bg-destructive/10"
              >
                <Trash2 className="h-4 w-4 mr-2" />
                Delete Citizen
              </Button>
            </div>

            {/* Record Death Form */}
            {showDeathForm && !citizen.is_deceased && (
              <div className="mt-4 p-4 rounded-lg border border-gray-200 bg-gray-50 space-y-3">
                <h3 className="font-medium text-sm">Record Death</h3>
                <div className="grid sm:grid-cols-2 gap-3">
                  <div className="space-y-1">
                    <Label className="text-xs">Date of Death *</Label>
                    <Input
                      type="date"
                      value={deathDate}
                      onChange={(e) => setDeathDate(e.target.value)}
                    />
                  </div>
                  <div className="space-y-1">
                    <Label className="text-xs">Cause of Death</Label>
                    <Input
                      placeholder="Optional"
                      value={causeOfDeath}
                      onChange={(e) => setCauseOfDeath(e.target.value)}
                    />
                  </div>
                </div>
                <div className="flex gap-2">
                  <Button
                    variant="default"
                    size="sm"
                    onClick={handleRecordDeath}
                    disabled={!deathDate || isSaving}
                  >
                    {isSaving ? "Saving..." : "Confirm Death Record"}
                  </Button>
                  <Button variant="outline" size="sm" onClick={() => setShowDeathForm(false)}>
                    Cancel
                  </Button>
                </div>
              </div>
            )}

            {/* Delete Confirmation */}
            {showDeleteConfirm && (
              <div className="mt-4 p-4 rounded-lg border border-destructive/30 bg-destructive/5 space-y-3">
                <p className="text-sm font-medium text-destructive">
                  Are you sure you want to permanently delete this citizen record? This action cannot be undone.
                </p>
                <div className="flex gap-2">
                  <Button
                    variant="destructive"
                    size="sm"
                    onClick={handleDelete}
                    disabled={isDeleting}
                  >
                    {isDeleting ? "Deleting..." : "Yes, Delete"}
                  </Button>
                  <Button variant="outline" size="sm" onClick={() => setShowDeleteConfirm(false)}>
                    Cancel
                  </Button>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </RegistryLayout>
  );
};

function DetailRow({ icon, label, value }: { icon: React.ReactNode; label: string; value: string }) {
  return (
    <div className="flex items-start gap-3">
      <span className="mt-0.5 text-muted-foreground">{icon}</span>
      <div>
        <p className="text-xs text-muted-foreground">{label}</p>
        <p className="text-sm font-medium">{value}</p>
      </div>
    </div>
  );
}

export default CitizenDetails;
