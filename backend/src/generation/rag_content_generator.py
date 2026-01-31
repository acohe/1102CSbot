"""RAG-Enhanced Content Generator for improved document quality."""

import logging
from typing import Any, Dict, List, Optional

from src.knowledge.retrieval import rag_retriever
from src.utils.anthropic_client import claude_client

logger = logging.getLogger(__name__)


class RAGContentGenerator:
    """
    Generate document content using RAG to improve quality.

    Uses real BIA examples from knowledge base to:
    - Learn structure and formatting
    - Extract proven language patterns
    - Ensure completeness
    - Improve compliance
    """

    def __init__(self):
        """Initialize RAG content generator."""
        self.logger = logging.getLogger(__name__)
        self.retriever = rag_retriever
        self.claude = claude_client

    def generate_with_examples(
        self,
        doc_type: str,
        acquisition_data: Dict[str, Any],
        system_prompt: str,
        user_prompt: str,
        top_k: int = 3
    ) -> str:
        """
        Generate content using RAG examples for guidance.

        Args:
            doc_type: Document type (sow, ige, acquisition_plan, etc.)
            acquisition_data: Acquisition information
            system_prompt: System prompt for AI
            user_prompt: User prompt for AI
            top_k: Number of examples to retrieve

        Returns:
            Generated content
        """
        # Retrieve relevant examples
        examples = self._retrieve_examples(doc_type, acquisition_data, top_k)

        if examples:
            # Extract patterns from examples
            patterns = self._extract_patterns(examples, doc_type)

            # Enhance prompt with examples
            enhanced_user_prompt = self._enhance_prompt_with_examples(
                user_prompt,
                examples,
                patterns
            )

            # Generate with examples
            try:
                content = self.claude.generate_text(
                    prompt=enhanced_user_prompt,
                    system_prompt=system_prompt
                )

                self.logger.info(f"Generated {doc_type} content using {len(examples)} examples")
                return content

            except Exception as e:
                self.logger.error(f"Error generating content with RAG: {e}")
                # Fallback to basic generation
                return self.claude.generate_text(prompt=user_prompt, system_prompt=system_prompt)

        else:
            # No examples found, use basic generation
            self.logger.warning(f"No examples found for {doc_type}, using basic generation")
            return self.claude.generate_text(prompt=user_prompt, system_prompt=system_prompt)

    def _retrieve_examples(
        self,
        doc_type: str,
        acquisition_data: Dict[str, Any],
        top_k: int
    ) -> List[Dict[str, Any]]:
        """
        Retrieve relevant examples from RAG system.

        Args:
            doc_type: Document type
            acquisition_data: Acquisition data
            top_k: Number of examples

        Returns:
            List of relevant examples
        """
        try:
            # Build query based on document type and requirement
            requirement = acquisition_data.get("requirement_description", "")
            acquisition_type = acquisition_data.get("acquisition_type", "")

            # Create targeted query
            query = f"{doc_type} for {requirement} {acquisition_type}"

            # Retrieve from RAG
            results = self.retriever.retrieve(
                query=query,
                top_k=top_k * 2,  # Get more, then filter
                similarity_threshold=0.6  # Only high-quality matches
            )

            # Filter for document type if metadata available
            filtered_results = []
            for result in results:
                metadata = result.get("metadata", {})
                category = metadata.get("category", "").lower()

                # Check if result matches document type
                if doc_type.lower() in category or self._is_relevant_example(result, doc_type):
                    filtered_results.append(result)

                if len(filtered_results) >= top_k:
                    break

            self.logger.info(f"Retrieved {len(filtered_results)} examples for {doc_type}")
            return filtered_results

        except Exception as e:
            self.logger.error(f"Error retrieving examples: {e}")
            return []

    def _is_relevant_example(self, result: Dict[str, Any], doc_type: str) -> bool:
        """
        Check if a result is relevant to the document type.

        Args:
            result: RAG result
            doc_type: Document type

        Returns:
            True if relevant
        """
        text = result.get("text", "").lower()
        metadata = result.get("metadata", {})

        # Keywords for each document type
        keywords_map = {
            "sow": ["statement of work", "scope", "deliverables", "performance"],
            "ige": ["independent government estimate", "cost estimate", "pricing"],
            "acquisition_plan": ["acquisition plan", "competition strategy", "milestones"],
            "market_research": ["market research", "sources", "vendors", "competition"],
        }

        keywords = keywords_map.get(doc_type.lower(), [])

        # Check if any keywords present
        return any(keyword in text for keyword in keywords)

    def _extract_patterns(
        self,
        examples: List[Dict[str, Any]],
        doc_type: str
    ) -> Dict[str, Any]:
        """
        Extract structural and content patterns from examples.

        Args:
            examples: List of example chunks
            doc_type: Document type

        Returns:
            Extracted patterns
        """
        patterns = {
            "sections_found": [],
            "common_language": [],
            "structure_notes": [],
            "quality_requirements": [],
        }

        # Analyze examples for patterns
        for example in examples:
            text = example.get("text", "")

            # Extract section headers
            sections = self._find_section_headers(text)
            patterns["sections_found"].extend(sections)

            # Extract quality-related phrases
            if doc_type == "sow":
                quality_phrases = self._extract_quality_phrases(text)
                patterns["quality_requirements"].extend(quality_phrases)

            # Extract structural notes
            if "deliverables" in text.lower():
                patterns["structure_notes"].append("Include detailed deliverables section")

            if "acceptance criteria" in text.lower():
                patterns["structure_notes"].append("Include acceptance criteria")

        # Deduplicate
        patterns["sections_found"] = list(set(patterns["sections_found"]))
        patterns["quality_requirements"] = list(set(patterns["quality_requirements"]))
        patterns["structure_notes"] = list(set(patterns["structure_notes"]))

        return patterns

    def _find_section_headers(self, text: str) -> List[str]:
        """
        Find section headers in text.

        Args:
            text: Document text

        Returns:
            List of section headers
        """
        headers = []

        # Common section patterns
        lines = text.split('\n')

        for line in lines:
            line = line.strip()

            # Check if line is likely a header
            if line.isupper() and len(line) < 100:
                headers.append(line)
            elif line.endswith(':') and len(line) < 100:
                headers.append(line)
            elif line.startswith(tuple(f"{i}." for i in range(1, 20))):
                headers.append(line)

        return headers

    def _extract_quality_phrases(self, text: str) -> List[str]:
        """
        Extract quality-related phrases from text.

        Args:
            text: Document text

        Returns:
            List of quality phrases
        """
        phrases = []

        # Look for quality indicators
        quality_keywords = [
            "must meet", "shall meet", "required to", "comply with",
            "EPA specifications", "standards", "certified",
            "quality assurance", "acceptance criteria"
        ]

        text_lower = text.lower()

        for keyword in quality_keywords:
            if keyword in text_lower:
                # Extract sentence containing keyword
                sentences = text.split('.')
                for sentence in sentences:
                    if keyword in sentence.lower():
                        phrases.append(sentence.strip())
                        break

        return phrases

    def _enhance_prompt_with_examples(
        self,
        original_prompt: str,
        examples: List[Dict[str, Any]],
        patterns: Dict[str, Any]
    ) -> str:
        """
        Enhance prompt with examples and patterns.

        Args:
            original_prompt: Original user prompt
            examples: Retrieved examples
            patterns: Extracted patterns

        Returns:
            Enhanced prompt
        """
        # Build examples section
        examples_text = "\n\n=== REFERENCE EXAMPLES FROM BIA ACQUISITIONS ===\n\n"

        for i, example in enumerate(examples, 1):
            text = example.get("text", "")
            source = example.get("metadata", {}).get("file_path", "Unknown")

            examples_text += f"Example {i} (Source: {source}):\n{text}\n\n"

        # Build patterns section
        patterns_text = "\n\n=== EXTRACTED PATTERNS ===\n\n"

        if patterns.get("sections_found"):
            patterns_text += "Common sections found in examples:\n"
            for section in patterns["sections_found"][:10]:
                patterns_text += f"- {section}\n"
            patterns_text += "\n"

        if patterns.get("structure_notes"):
            patterns_text += "Structural requirements:\n"
            for note in patterns["structure_notes"]:
                patterns_text += f"- {note}\n"
            patterns_text += "\n"

        if patterns.get("quality_requirements"):
            patterns_text += "Quality language examples:\n"
            for req in patterns["quality_requirements"][:5]:
                patterns_text += f"- {req}\n"
            patterns_text += "\n"

        # Combine into enhanced prompt
        enhanced_prompt = f"""{original_prompt}

{examples_text}

{patterns_text}

IMPORTANT INSTRUCTIONS:
1. Use the examples above as reference for structure, language, and detail level
2. Include all sections commonly found in the examples
3. Match the professional tone and specific language used in BIA documents
4. Ensure your response is as detailed and complete as the examples
5. Do not copy verbatim - adapt the patterns to the specific requirement
6. Include all structural elements identified in the patterns
"""

        return enhanced_prompt

    def validate_against_examples(
        self,
        generated_content: str,
        examples: List[Dict[str, Any]],
        doc_type: str
    ) -> Dict[str, Any]:
        """
        Validate generated content against examples.

        Args:
            generated_content: Generated document content
            examples: Reference examples
            doc_type: Document type

        Returns:
            Validation report
        """
        report = {
            "is_valid": True,
            "completeness_score": 0.0,
            "issues": [],
            "suggestions": [],
        }

        # Extract patterns from examples
        patterns = self._extract_patterns(examples, doc_type)

        # Check if generated content includes common sections
        sections_found = patterns.get("sections_found", [])
        missing_sections = []

        for section in sections_found[:10]:  # Check top 10 common sections
            if section.lower() not in generated_content.lower():
                missing_sections.append(section)

        if missing_sections:
            report["issues"].append(f"Missing common sections: {', '.join(missing_sections)}")
            report["suggestions"].append("Consider adding these sections based on BIA examples")

        # Check length relative to examples
        avg_example_length = sum(len(ex.get("text", "")) for ex in examples) / max(len(examples), 1)
        generated_length = len(generated_content)

        if generated_length < avg_example_length * 0.5:
            report["issues"].append("Generated content is significantly shorter than examples")
            report["suggestions"].append("Add more detail to match example completeness")

        # Calculate completeness score
        if not report["issues"]:
            report["completeness_score"] = 1.0
        else:
            # Reduce score based on issues
            report["completeness_score"] = max(0.0, 1.0 - (len(report["issues"]) * 0.2))

        report["is_valid"] = report["completeness_score"] >= 0.7

        return report


# Global instance
rag_content_generator = RAGContentGenerator()
