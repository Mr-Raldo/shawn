import { useState, useEffect } from "react";
import { Link } from "react-router-dom";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import RegistryLayout from "@/components/layout/RegistryLayout";
import {
  Users,
  UserPlus,
  Search,
  Heart,
  HeartOff,
  ChevronLeft,
  ChevronRight,
  Eye,
} from "lucide-react";
import { registryAPI, CitizenResponse, ApiError } from "@/lib/api";

const RegistryDashboard = () => {
  const [citizens, setCitizens] = useState<CitizenResponse[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [pageSize] = useState(10);
  const [search, setSearch] = useState("");
  const [searchInput, setSearchInput] = useState("");
  const [statusFilter, setStatusFilter] = useState<string>("");
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState("");

  // Stats
  const [totalAll, setTotalAll] = useState(0);
  const [totalAlive, setTotalAlive] = useState(0);
  const [totalDeceased, setTotalDeceased] = useState(0);

  const fetchCitizens = async () => {
    setIsLoading(true);
    setError("");
    try {
      const res = await registryAPI.listCitizens(page, pageSize, search || undefined, statusFilter || undefined);
      setCitizens(res.citizens);
      setTotal(res.total);
    } catch (err) {
      const apiErr = err as ApiError | Error;
      setError("message" in apiErr ? apiErr.message : "Failed to load citizens");
    } finally {
      setIsLoading(false);
    }
  };

  const fetchStats = async () => {
    try {
      const [all, alive, deceased] = await Promise.all([
        registryAPI.listCitizens(1, 1),
        registryAPI.listCitizens(1, 1, undefined, "alive"),
        registryAPI.listCitizens(1, 1, undefined, "deceased"),
      ]);
      setTotalAll(all.total);
      setTotalAlive(alive.total);
      setTotalDeceased(deceased.total);
    } catch {
      // stats are non-critical
    }
  };

  useEffect(() => {
    fetchCitizens();
  }, [page, search, statusFilter]);

  useEffect(() => {
    fetchStats();
  }, []);

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    setPage(1);
    setSearch(searchInput);
  };

  const totalPages = Math.ceil(total / pageSize);

  return (
    <RegistryLayout>
      <div className="py-8 bg-muted/30">
        <div className="container">
          {/* Page Header */}
          <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4 mb-8">
            <div>
              <h1 className="text-3xl font-bold">Civil Registry</h1>
              <p className="text-muted-foreground mt-1">
                Manage citizen records in the National Civil Registry
              </p>
            </div>
            <Button variant="gov-primary" asChild>
              <Link to="/registry/add">
                <UserPlus className="h-4 w-4 mr-2" />
                Add Citizen
              </Link>
            </Button>
          </div>

          {/* Stats Cards */}
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 mb-8">
            <div className="bg-card rounded-lg border border-border p-5 flex items-center gap-4">
              <div className="h-12 w-12 rounded-lg bg-primary/10 flex items-center justify-center">
                <Users className="h-6 w-6 text-primary" />
              </div>
              <div>
                <p className="text-2xl font-bold">{totalAll}</p>
                <p className="text-sm text-muted-foreground">Total Citizens</p>
              </div>
            </div>
            <div className="bg-card rounded-lg border border-border p-5 flex items-center gap-4">
              <div className="h-12 w-12 rounded-lg bg-green-100 flex items-center justify-center">
                <Heart className="h-6 w-6 text-green-600" />
              </div>
              <div>
                <p className="text-2xl font-bold">{totalAlive}</p>
                <p className="text-sm text-muted-foreground">Alive</p>
              </div>
            </div>
            <div className="bg-card rounded-lg border border-border p-5 flex items-center gap-4">
              <div className="h-12 w-12 rounded-lg bg-gray-100 flex items-center justify-center">
                <HeartOff className="h-6 w-6 text-gray-500" />
              </div>
              <div>
                <p className="text-2xl font-bold">{totalDeceased}</p>
                <p className="text-sm text-muted-foreground">Deceased</p>
              </div>
            </div>
          </div>

          {/* Search & Filters */}
          <div className="bg-card rounded-lg border border-border p-4 mb-6">
            <div className="flex flex-col sm:flex-row gap-3">
              <form onSubmit={handleSearch} className="flex-1 flex gap-2">
                <div className="relative flex-1">
                  <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
                  <Input
                    placeholder="Search by name or National ID..."
                    value={searchInput}
                    onChange={(e) => setSearchInput(e.target.value)}
                    className="pl-10"
                  />
                </div>
                <Button type="submit" variant="outline">
                  Search
                </Button>
              </form>
              <div className="flex gap-2">
                <Button
                  variant={statusFilter === "" ? "default" : "outline"}
                  size="sm"
                  onClick={() => { setStatusFilter(""); setPage(1); }}
                >
                  All
                </Button>
                <Button
                  variant={statusFilter === "alive" ? "default" : "outline"}
                  size="sm"
                  onClick={() => { setStatusFilter("alive"); setPage(1); }}
                >
                  Alive
                </Button>
                <Button
                  variant={statusFilter === "deceased" ? "default" : "outline"}
                  size="sm"
                  onClick={() => { setStatusFilter("deceased"); setPage(1); }}
                >
                  Deceased
                </Button>
              </div>
            </div>
          </div>

          {/* Error */}
          {error && (
            <div className="mb-4 p-4 rounded-md bg-destructive/10 border border-destructive/30 text-sm text-destructive">
              {error}
            </div>
          )}

          {/* Citizens Table */}
          <div className="bg-card rounded-lg border border-border overflow-hidden">
            {isLoading ? (
              <div className="p-12 text-center text-muted-foreground">Loading citizens...</div>
            ) : citizens.length === 0 ? (
              <div className="p-12 text-center text-muted-foreground">
                No citizens found.{" "}
                {search && (
                  <button onClick={() => { setSearch(""); setSearchInput(""); }} className="text-primary hover:underline">
                    Clear search
                  </button>
                )}
              </div>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead>
                    <tr className="border-b border-border bg-muted/50">
                      <th className="text-left font-medium p-3">National ID</th>
                      <th className="text-left font-medium p-3">Full Name</th>
                      <th className="text-left font-medium p-3">Date of Birth</th>
                      <th className="text-left font-medium p-3">Gender</th>
                      <th className="text-left font-medium p-3">Status</th>
                      <th className="text-right font-medium p-3">Actions</th>
                    </tr>
                  </thead>
                  <tbody>
                    {citizens.map((citizen) => (
                      <tr key={citizen.national_id} className="border-b border-border last:border-0 hover:bg-muted/30 transition-colors">
                        <td className="p-3 font-mono text-xs">{citizen.national_id}</td>
                        <td className="p-3 font-medium">{citizen.full_name}</td>
                        <td className="p-3">{citizen.date_of_birth}</td>
                        <td className="p-3">{citizen.gender || "-"}</td>
                        <td className="p-3">
                          {citizen.is_deceased ? (
                            <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-gray-100 text-gray-600 text-xs font-medium">
                              <HeartOff className="h-3 w-3" />
                              Deceased
                            </span>
                          ) : (
                            <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-green-50 text-green-700 text-xs font-medium">
                              <Heart className="h-3 w-3" />
                              Alive
                            </span>
                          )}
                        </td>
                        <td className="p-3 text-right">
                          <Button variant="ghost" size="sm" asChild>
                            <Link to={`/registry/citizen/${citizen.national_id}`}>
                              <Eye className="h-4 w-4 mr-1" />
                              View
                            </Link>
                          </Button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}

            {/* Pagination */}
            {totalPages > 1 && (
              <div className="flex items-center justify-between p-4 border-t border-border">
                <p className="text-sm text-muted-foreground">
                  Showing {(page - 1) * pageSize + 1}-{Math.min(page * pageSize, total)} of {total}
                </p>
                <div className="flex items-center gap-2">
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => setPage(page - 1)}
                    disabled={page <= 1}
                  >
                    <ChevronLeft className="h-4 w-4" />
                  </Button>
                  <span className="text-sm font-medium px-2">
                    Page {page} of {totalPages}
                  </span>
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => setPage(page + 1)}
                    disabled={page >= totalPages}
                  >
                    <ChevronRight className="h-4 w-4" />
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

export default RegistryDashboard;
