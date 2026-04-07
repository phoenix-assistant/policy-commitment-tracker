"""Document source definitions for AI companies."""

from .models import DocumentType

# All tracked policy documents
DOCUMENT_SOURCES = {
    "openai": {
        "name": "OpenAI",
        "website": "https://openai.com",
        "logo_url": "https://openai.com/favicon.ico",
        "documents": [
            {
                "name": "OpenAI Charter",
                "slug": "charter",
                "url": "https://openai.com/charter",
                "type": DocumentType.CHARTER,
            },
            {
                "name": "Usage Policy",
                "slug": "usage-policy",
                "url": "https://openai.com/policies/usage-policies",
                "type": DocumentType.SAFETY_POLICY,
            },
            {
                "name": "Terms of Use",
                "slug": "terms-of-use",
                "url": "https://openai.com/policies/terms-of-use",
                "type": DocumentType.TERMS_OF_SERVICE,
            },
            {
                "name": "Safety Best Practices",
                "slug": "safety-best-practices",
                "url": "https://openai.com/safety",
                "type": DocumentType.SAFETY_POLICY,
            },
            {
                "name": "Model Spec",
                "slug": "model-spec",
                "url": "https://openai.com/index/introducing-the-model-spec/",
                "type": DocumentType.SAFETY_POLICY,
            },
        ],
    },
    "anthropic": {
        "name": "Anthropic",
        "website": "https://anthropic.com",
        "logo_url": "https://anthropic.com/favicon.ico",
        "documents": [
            {
                "name": "Responsible Scaling Policy",
                "slug": "rsp",
                "url": "https://www.anthropic.com/news/anthropics-responsible-scaling-policy",
                "type": DocumentType.RSP,
            },
            {
                "name": "Core Views on AI Safety",
                "slug": "core-views",
                "url": "https://www.anthropic.com/news/core-views-on-ai-safety",
                "type": DocumentType.AI_PRINCIPLES,
            },
            {
                "name": "Usage Policy",
                "slug": "usage-policy",
                "url": "https://www.anthropic.com/legal/aup",
                "type": DocumentType.SAFETY_POLICY,
            },
            {
                "name": "Terms of Service",
                "slug": "terms-of-service",
                "url": "https://www.anthropic.com/legal/consumer-terms",
                "type": DocumentType.TERMS_OF_SERVICE,
            },
            {
                "name": "Claude Character",
                "slug": "claude-character",
                "url": "https://www.anthropic.com/news/claude-character",
                "type": DocumentType.AI_PRINCIPLES,
            },
        ],
    },
    "google-deepmind": {
        "name": "Google DeepMind",
        "website": "https://deepmind.google",
        "logo_url": "https://deepmind.google/favicon.ico",
        "documents": [
            {
                "name": "Google AI Principles",
                "slug": "ai-principles",
                "url": "https://ai.google/responsibility/principles/",
                "type": DocumentType.AI_PRINCIPLES,
            },
            {
                "name": "Responsible AI Practices",
                "slug": "responsible-ai-practices",
                "url": "https://ai.google/responsibility/responsible-ai-practices/",
                "type": DocumentType.SAFETY_POLICY,
            },
            {
                "name": "Gemini API Terms",
                "slug": "gemini-api-terms",
                "url": "https://ai.google.dev/terms",
                "type": DocumentType.TERMS_OF_SERVICE,
            },
            {
                "name": "DeepMind Safety Research",
                "slug": "safety-research",
                "url": "https://deepmind.google/about/safety/",
                "type": DocumentType.SAFETY_POLICY,
            },
        ],
    },
    "meta": {
        "name": "Meta AI",
        "website": "https://ai.meta.com",
        "logo_url": "https://ai.meta.com/favicon.ico",
        "documents": [
            {
                "name": "Responsible AI",
                "slug": "responsible-ai",
                "url": "https://ai.meta.com/responsible-ai/",
                "type": DocumentType.AI_PRINCIPLES,
            },
            {
                "name": "Llama License",
                "slug": "llama-license",
                "url": "https://llama.meta.com/llama3_1/license/",
                "type": DocumentType.TERMS_OF_SERVICE,
            },
            {
                "name": "Terms of Service",
                "slug": "terms-of-service",
                "url": "https://www.facebook.com/terms.php",
                "type": DocumentType.TERMS_OF_SERVICE,
            },
        ],
    },
    "microsoft": {
        "name": "Microsoft",
        "website": "https://microsoft.com",
        "logo_url": "https://microsoft.com/favicon.ico",
        "documents": [
            {
                "name": "Responsible AI Principles",
                "slug": "responsible-ai",
                "url": "https://www.microsoft.com/en-us/ai/responsible-ai",
                "type": DocumentType.AI_PRINCIPLES,
            },
            {
                "name": "AI Services Terms",
                "slug": "ai-services-terms",
                "url": "https://www.microsoft.com/en-us/legal/terms-of-use",
                "type": DocumentType.TERMS_OF_SERVICE,
            },
            {
                "name": "Azure OpenAI Code of Conduct",
                "slug": "azure-openai-code-of-conduct",
                "url": "https://learn.microsoft.com/en-us/legal/cognitive-services/openai/code-of-conduct",
                "type": DocumentType.SAFETY_POLICY,
            },
        ],
    },
    "xai": {
        "name": "xAI",
        "website": "https://x.ai",
        "logo_url": "https://x.ai/favicon.ico",
        "documents": [
            {
                "name": "Terms of Service",
                "slug": "terms-of-service",
                "url": "https://x.ai/legal/terms-of-service",
                "type": DocumentType.TERMS_OF_SERVICE,
            },
            {
                "name": "Privacy Policy",
                "slug": "privacy-policy",
                "url": "https://x.ai/legal/privacy-policy",
                "type": DocumentType.OTHER,
            },
        ],
    },
    "mistral": {
        "name": "Mistral AI",
        "website": "https://mistral.ai",
        "logo_url": "https://mistral.ai/favicon.ico",
        "documents": [
            {
                "name": "Terms of Service",
                "slug": "terms-of-service",
                "url": "https://mistral.ai/terms/",
                "type": DocumentType.TERMS_OF_SERVICE,
            },
            {
                "name": "About - Mission",
                "slug": "about",
                "url": "https://mistral.ai/company/",
                "type": DocumentType.CHARTER,
            },
        ],
    },
    "cohere": {
        "name": "Cohere",
        "website": "https://cohere.com",
        "logo_url": "https://cohere.com/favicon.ico",
        "documents": [
            {
                "name": "Terms of Use",
                "slug": "terms-of-use",
                "url": "https://cohere.com/terms-of-use",
                "type": DocumentType.TERMS_OF_SERVICE,
            },
            {
                "name": "Usage Guidelines",
                "slug": "usage-guidelines",
                "url": "https://docs.cohere.com/docs/usage-guidelines",
                "type": DocumentType.SAFETY_POLICY,
            },
        ],
    },
    "amazon": {
        "name": "Amazon (Bedrock)",
        "website": "https://aws.amazon.com/bedrock",
        "logo_url": "https://aws.amazon.com/favicon.ico",
        "documents": [
            {
                "name": "AWS Service Terms - Bedrock",
                "slug": "bedrock-service-terms",
                "url": "https://aws.amazon.com/service-terms/",
                "type": DocumentType.TERMS_OF_SERVICE,
            },
            {
                "name": "AWS Responsible AI Policy",
                "slug": "responsible-ai",
                "url": "https://aws.amazon.com/machine-learning/responsible-ai/policy/",
                "type": DocumentType.AI_PRINCIPLES,
            },
        ],
    },
    "apple": {
        "name": "Apple",
        "website": "https://apple.com",
        "logo_url": "https://apple.com/favicon.ico",
        "documents": [
            {
                "name": "Machine Learning Research",
                "slug": "ml-research",
                "url": "https://machinelearning.apple.com/",
                "type": DocumentType.AI_PRINCIPLES,
            },
            {
                "name": "Privacy - AI",
                "slug": "privacy-ai",
                "url": "https://www.apple.com/privacy/",
                "type": DocumentType.SAFETY_POLICY,
            },
        ],
    },
}


def get_all_documents() -> list[dict]:
    """Get flat list of all documents to track."""
    documents = []
    for company_slug, company_data in DOCUMENT_SOURCES.items():
        for doc in company_data["documents"]:
            documents.append(
                {
                    "company_slug": company_slug,
                    "company_name": company_data["name"],
                    **doc,
                }
            )
    return documents


def get_company_count() -> int:
    """Get number of companies being tracked."""
    return len(DOCUMENT_SOURCES)


def get_document_count() -> int:
    """Get total number of documents being tracked."""
    return sum(len(c["documents"]) for c in DOCUMENT_SOURCES.values())
