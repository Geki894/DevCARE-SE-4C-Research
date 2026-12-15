/** Proposed nested risk.conventionAssessment only. No product imports. */
type Band = "LOW" | "MEDIUM" | "HIGH" | "CRITICAL"
type Rule = "curly" | "no-nested-ternary" | "object-shorthand"
type Triple<T> = [T,T,T]
type Counts = [positiveSites:number,eligibleSites:number]
type Positions = [line:number,column:number][]
interface NumericPart {
  weight: number
  value: number
  term: number
}
interface Measurement extends NumericPart {
  metric: "churn" | "branches" | "sites"
  raw: number
  less: number
  equal: number
  N: number
}
interface SiteRate {
  rule: Rule
  m: number
  k: number
  n: number
  source: "AUTHOR" | "REFERENCE"
  q: number
  mq: number
}
interface Explanation {
  version: string
  referenceId: string
  referenceSHA256: string
  inclusiveMinimums: Triple<number>
  asOf: string
  priorPRs: number
  history: "NO_SITES" | "MIXED" | "AUTHOR" | "REFERENCE"
  parts: Triple<Measurement>
  c4: NumericPart & {rules: Triple<SiteRate>, L:number}
  score: number
  conventionLevel: Band
  priorEvidence: {case:string,pr:number,merged:string,counts:Triple<Counts>}[]
  evidence: {
    baseSha:string
    headSha:string
    files:{
      path:string
      previous:string
      spans:[oldStart:number,deleted:number,newStart:number,added:number][]
      locations:[curly:Positions,ternary:Positions,property:Positions,branch:Positions]
    }[]
    findings:{path:string,line:number,rule:Rule,base:number,head:number}[]
  }
}
export type ConventionAssessment = {
  confidence:null
  reasonCodes:string[]
} & (
  | {status:"COMPLETE",score:number,level:Band,convention:Explanation}
  | {status:"COMPLETE",score:null,level:Band,convention:null} // restricted view
  | {status:"UNDETERMINED",score:null,level:null|"CRITICAL",convention:null}
)

