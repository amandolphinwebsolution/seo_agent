def get_agent_tools_schema():
    return [
        {
            "type": "function",
            "function": {
                "name": "fetch_source",
                "description": "Fetch website HTML, GitHub repository source, or local folder source.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "source": {
                            "type": "string",
                            "description": "Website URL, GitHub repository URL, or folder path.",
                        }
                    },
                    "required": ["source"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "parse_html",
                "description": "Parse HTML and extract SEO metadata.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "html": {
                            "type": "string",
                            "description": "Raw HTML content.",
                        }
                    },
                    "required": ["html"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "analyze_seo",
                "description": "Analyze SEO factors and generate SEO scores.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "parsed_data": {
                            "type": "object",
                            "description": "Parsed SEO metadata object.",
                        }
                    },
                    "required": ["parsed_data"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "report_writer",
                "description": "Generate PDF SEO audit report.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "analysis_result": {
                            "type": "object",
                            "description": "SEO analysis result object.",
                        }
                    },
                    "required": ["analysis_result"],
                },
            },
        },
    ]
