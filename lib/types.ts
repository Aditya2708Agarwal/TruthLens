export type Verdict = "supported" | "contradicted" | "uncertain";
export type VerificationMode = "general" | "academic" | "uploaded";
export type SourceType = "research-paper" | "official-documentation" | "news-article" | "reference" | "web-page";
export interface RetrievalSummary { provider:"langsearch"; status:"not_configured"|"not_needed"|"completed"|"partial"|"failed"; searchedClaims:number; failedSearches:number; webPages:number; }
export interface Evidence { id:string; title:string; passage:string; sourceType:SourceType; relevance:number; url?:string; origin?:"curated"|"langsearch"; nli?: { entailment:number; contradiction:number; neutral:number }; }
export interface Claim { id:string; text:string; verdict:Verdict; confidence:number|null; explanation:string; evidence:Evidence[]; start?:number; end?:number; uncertaintyScore?:number|null; }
export interface VerificationReport { id:string; question?:string; response:string; reliabilityScore:number|null; createdAt:string; mode:VerificationMode; claims:Claim[]; assessment?:string; scoreMethod?:string; sourceScope?:string; retrieval?:RetrievalSummary; verifiedResponse?:string; modelInfo?:{embedding:string;nli:string}; uncertaintyStatus?:"not_configured"|"completed"|"failed"; uncertaintyScore?:number|null; }
export interface ReportListItem { id:string; title:string; preview:string; createdAt:string; mode:VerificationMode; supported:number; contradicted:number; uncertain:number; total:number; supportedShare:number|null; }

