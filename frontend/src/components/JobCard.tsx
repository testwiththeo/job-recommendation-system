import Link from "next/link";
import { MapPin, Building2, Clock, ChevronRight } from "lucide-react";

interface JobCardProps {
  title: string;
  company: string;
  location: string;
  type: string;
  matchScore?: number;
  tags: string[];
}

export default function JobCard({ title, company, location, type, matchScore, tags }: JobCardProps) {
  return (
    <div className="bg-white rounded-2xl p-6 shadow-sm border border-gray-100 hover:shadow-md hover:border-primary/30 transition-all group flex flex-col h-full">
      <div className="flex justify-between items-start mb-4">
        <div className="w-12 h-12 rounded-xl bg-blue-50 flex items-center justify-center shrink-0 border border-blue-100">
          <Building2 className="w-6 h-6 text-primary" />
        </div>
        {matchScore && (
          <div className="bg-green-50 border border-green-100 text-green-700 text-xs font-bold px-3 py-1 rounded-full flex items-center gap-1">
            <span className="w-1.5 h-1.5 rounded-full bg-green-500 animate-pulse"></span>
            {matchScore}% Match
          </div>
        )}
      </div>
      
      <h3 className="font-bold text-lg text-charcoal mb-1 group-hover:text-primary transition-colors">
        {title}
      </h3>
      <p className="text-gray-500 text-sm mb-4 font-medium">{company}</p>
      
      <div className="flex flex-col gap-2 mb-6">
        <div className="flex items-center text-xs text-gray-500">
          <MapPin className="w-4 h-4 mr-2 opacity-70" />
          {location}
        </div>
        <div className="flex items-center text-xs text-gray-500">
          <Clock className="w-4 h-4 mr-2 opacity-70" />
          {type}
        </div>
      </div>
      
      <div className="flex flex-wrap gap-2 mb-6 flex-grow">
        {tags.map((tag, idx) => (
          <span key={idx} className="bg-neutral-gray text-gray-600 text-xs px-3 py-1 rounded-md font-medium">
            {tag}
          </span>
        ))}
      </div>
      
      <Link 
        href="#" 
        className="w-full flex items-center justify-center gap-2 bg-white text-charcoal border border-gray-200 hover:bg-primary hover:text-white hover:border-primary font-medium py-2.5 rounded-xl transition-all"
      >
        Lihat Detail <ChevronRight className="w-4 h-4" />
      </Link>
    </div>
  );
}
