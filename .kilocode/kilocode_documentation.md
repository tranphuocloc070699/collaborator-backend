# Tài liệu Kilo Code

*Thu thập từ https://kilocode.ai/docs/*


---


## Custom Instructions


# Custom Instructions

Custom Instructions allow you to personalize how Kilo Code behaves, providing specific guidance that shapes responses, coding style, and decision-making processes.

## What Are Custom Instructions?​

Custom Instructions define specific Extension behaviors, preferences, and constraints beyond Kilo's basic role definition. Examples include coding style, documentation standards, testing requirements, and workflow guidelines.

Custom Instructions vs Rules

Custom Instructions are IDE-wide and are applied across all workspaces and maintain your preferences regardless of which project you're working on. Unlike Instructions, [Custom Rules](/docs/advanced-usage/custom-rules) are project specific and allow you to setup workspace-based ruleset.

## Setting Custom Instructions​

**How to set them:**

![Kilo Code Modes tab showing global custom instructions interface](/docs/img/custom-instructions/custom-instructions.png)

  1. **Open Modes Tab:** Click the __icon in the Kilo Code top menu bar
  2. **Find Section:** Find the "Custom Instructions for All Modes" section
  3. **Enter Instructions:** Enter your instructions in the text area
  4. **Save Changes:** Click "Done" to save your changes



#### Mode-Specific Instructions​

Mode-specific instructions can be set using the Modes Tab

![Kilo Code Modes tab showing mode-specific custom instructions interface](/docs/img/custom-instructions/custom-instructions-3.png)

  * **Open Tab:** Click the __icon in the Kilo Code top menu bar

  * **Select Mode:** Under the Modes heading, click the button for the mode you want to customize

  * **Enter Instructions:** Enter your instructions in the text area under "Mode-specific Custom Instructions (optional)"

  * **Save Changes:** Click "Done" to save your changes

Global Mode Rules

If the mode itself is global (not workspace-specific), any custom instructions you set for it will also apply globally for that mode across all workspaces.




## Related Features​

  * [Custom Modes](/docs/features/custom-modes)
  * [Custom Rules](/docs/advanced-usage/custom-rules)
  * [Settings Management](/docs/features/settings-management)
  * [Auto-Approval Settings](/docs/features/auto-approving-actions)


---


## Custom Rules


# Custom Rules

Custom rules provide a powerful way to define project-specific and global behaviors and constraints for the Kilo Code AI agent. With custom rules, you can ensure consistent formatting, restrict access to sensitive files, enforce coding standards, and customize the AI's behavior for your specific project needs or across all projects.

## Overview​

Custom rules allow you to create text-based instructions that all AI models will follow when interacting with your project. These rules act as guardrails and conventions that are consistently respected across all interactions with your codebase. Rules can be managed through both the file system and the built-in UI interface.

## Rule Format​

Custom rules can be written in plain text, but Markdown format is recommended for better structure and comprehension by the AI models. The structured nature of Markdown helps the models parse and understand your rules more effectively.

  * Use Markdown headers (`#`, `##`, etc.) to define rule categories
  * Use lists (`-`, `*`) to enumerate specific items or constraints
  * Use code blocks (` `) to include code examples when needed



## Rule Types​

Kilo Code supports two types of custom rules:

  * **Project Rules** : Apply only to the current project workspace
  * **Global Rules** : Apply across all projects and workspaces



UI Support

The built-in rules management UI is available for general rules only. Mode-specific rules must be managed through the file system.

## Rule Location​

### Project Rules​

Custom rules are primarily loaded from the **`.kilocode/rules/` directory**. This is the recommended approach for organizing your project-specific rules. Each rule is typically placed in its own Markdown file with a descriptive name:
    
    
    project/  
    ├── .kilocode/  
    │   ├── rules/  
    │   │   ├── formatting.md  
    │   │   ├── restricted_files.md  
    │   │   └── naming_conventions.md  
    ├── src/  
    └── ...  
    

### Global Rules​

Global rules are stored in your home directory and apply to all projects:
    
    
    ~/.kilocode/  
    ├── rules/  
    │   ├── coding_standards.md  
    │   ├── security_guidelines.md  
    │   └── documentation_style.md  
    

## Managing Rules Through the UI​

Kilo Code provides a built-in interface for managing your custom rules without manually editing files in the `.kilocode/rules/` directories. To access the UI, click on the __icon in the**bottom right corner** of the Kilo Code window.

You can access the rules management UI to:

  * View all active rules (both project and global)
  * Toggle rules on/off without deleting them
  * Create and edit rules directly in the interface
  * Organize rules by category and priority



## Rule Loading Order​

### General Rules (Any Mode)​

Rules are loaded in the following priority order:

  1. **Global rules** from `~/.kilocode/rules/` directory
  2. **Project rules** from `.kilocode/rules/` directory
  3. **Legacy fallback files** (for backward compatibility):
     * `.roorules`
     * `.clinerules`
     * `.kilocoderules` (deprecated)



When both global and project rules exist, they are combined with project rules taking precedence over global rules for conflicting directives.

note

We strongly recommend keeping your rules in the `.kilocode/rules/` folder as it provides better organization and is the preferred approach for future versions. The folder-based structure allows for more granular rule organization and clearer separation of concerns. The legacy file-based approach is maintained for backward compatibility but may be subject to change in future releases.

### Mode-Specific Rules​

Additionally, the system supports mode-specific rules, which are loaded separately and have their own priority order:

  1. First, it checks for `.kilocode/rules-${mode}/` directory
  2. If that doesn't exist or is empty, it falls back to `.kilocoderules-${mode}` file (deprecated)



Currently, mode-specific rules are only supported at the project level. When both generic rules and mode-specific rules exist, the mode-specific rules are given priority in the final output.

## Creating Custom Rules​

### Using the UI Interface​

![Rules tab in Kilo Code](/docs/img/custom-rules/rules-ui.png)

The easiest way to create and manage rules is through the built-in UI:

  1. Access the rules management interface from the Kilo Code panel
  2. Choose between creating project-specific or global rules
  3. Use the interface to create, edit, or toggle rules
  4. Rules are automatically saved and applied immediately



### Using the File System​

To create rules manually:

**For Project Rules:**

  1. Create the `.kilocode/rules/` directory if it doesn't already exist
  2. Create a new Markdown file with a descriptive name in this directory
  3. Write your rule using Markdown formatting
  4. Save the file



**For Global Rules:**

  1. Create the `~/.kilocode/rules/` directory if it doesn't already exist
  2. Create a new Markdown file with a descriptive name in this directory
  3. Write your rule using Markdown formatting
  4. Save the file



Rules will be automatically applied to all future Kilo Code interactions. Any new changes will be applied immediately.

## Example Rules​

### Example 1: Table Formatting​
    
    
    # Tables  
    When printing tables, always add an exclamation mark to each column header  
    

This simple rule instructs the AI to add exclamation marks to all table column headers when generating tables in your project.

### Example 2: Restricted File Access​
    
    
    # Restricted files  
    Files in the list contain sensitive data, they MUST NOT be read  
    - supersecrets.txt  
    - credentials.json  
    - .env  
    

This rule prevents the AI from reading or accessing sensitive files, even if explicitly requested to do so.

![Kilo Code ignores request to read sensitive file](/docs/img/custom-rules/custom-rules.png)

## Use Cases​

Custom rules can be applied to a wide variety of scenarios:

  * **Code Style** : Enforce consistent formatting, naming conventions, and documentation styles
  * **Security Controls** : Prevent access to sensitive files or directories
  * **Project Structure** : Define where different types of files should be created
  * **Documentation Requirements** : Specify documentation formats and requirements
  * **Testing Patterns** : Define how tests should be structured
  * **API Usage** : Specify how APIs should be used and documented
  * **Error Handling** : Define error handling conventions



## Examples of Custom Rules​

  * "Strictly follow code style guide [your project-specific code style guide]"
  * "Always use spaces for indentation, with a width of 4 spaces"
  * "Use camelCase for variable names"
  * "Write unit tests for all new functions"
  * "Explain your reasoning before providing code"
  * "Focus on code readability and maintainability"
  * "Prioritize using the most common library in the community"
  * "When adding new features to websites, ensure they are responsive and accessible"



## Best Practices​

  * **Be Specific** : Clearly define the scope and intent of each rule
  * **Use Categories** : Organize related rules under common headers
  * **Separate Concerns** : Use different files for different types of rules
  * **Use Examples** : Include examples to illustrate the expected behavior
  * **Keep It Simple** : Rules should be concise and easy to understand
  * **Update Regularly** : Review and update rules as project requirements change



Pro Tip: File-Based Team Standards

When working in team environments, placing `.kilocode/rules/codestyle.md` files under version control allows you to standardize Kilo's behavior across your entire development team. This ensures consistent code style, documentation practices, and development workflows for everyone on the project.

## Limitations​

  * Rules are applied on a best-effort basis by the AI models
  * Complex rules may require multiple examples for clear understanding
  * Project rules apply only to the project in which they are defined
  * Global rules apply across all projects



## Troubleshooting​

If your custom rules aren't being properly followed:

  1. **Check rule status in the UI** : Use the rules management interface to verify that your rules are active and properly loaded
  2. **Verify rule formatting** : Ensure that your rules are properly formatted with clear Markdown structure
  3. **Check rule locations** : Ensure that your rules are located in supported locations:
     * Global rules: `~/.kilocode/rules/` directory
     * Project rules: `.kilocode/rules/` directory
     * Legacy files: `.kilocoderules`, `.roorules`, or `.clinerules`
  4. **Rule specificity** : Verify that the rules are specific and unambiguous
  5. **Restart VS Code** : Restart VS Code to ensure the rules are properly loaded



## Related Features​

  * [Custom Modes](/docs/features/custom-modes)
  * [Custom Instructions](/docs/advanced-usage/custom-instructions)
  * [Settings Management](/docs/features/settings-management)
  * [Auto-Approval Settings](/docs/features/auto-approving-actions)


---


## Using Local Models


# Using Local Models

Kilo Code supports running language models locally on your own machine using [Ollama](https://ollama.com/) and [LM Studio](https://lmstudio.ai/). This offers several advantages:

  * **Privacy:** Your code and data never leave your computer.
  * **Offline Access:** You can use Kilo Code even without an internet connection.
  * **Cost Savings:** Avoid API usage fees associated with cloud-based models.
  * **Customization:** Experiment with different models and configurations.



**However, using local models also has some drawbacks:**

  * **Resource Requirements:** Local models can be resource-intensive, requiring a powerful computer with a good CPU and, ideally, a dedicated GPU.
  * **Setup Complexity:** Setting up local models can be more complex than using cloud-based APIs.
  * **Model Performance:** The performance of local models can vary significantly. While some are excellent, they may not always match the capabilities of the largest, most advanced cloud models.
  * **Limited Features** : Local models (and many online models) often do not support advanced features such as prompt caching, computer use, and others.



## Supported Local Model Providers​

Kilo Code currently supports two main local model providers:

  1. **Ollama:** A popular open-source tool for running large language models locally. It supports a wide range of models.
  2. **LM Studio:** A user-friendly desktop application that simplifies the process of downloading, configuring, and running local models. It also provides a local server that emulates the OpenAI API.



## Setting Up Local Models​

For detailed setup instructions, see:

  * [Setting up Ollama](/docs/providers/ollama)
  * [Setting up LM Studio](/docs/providers/lmstudio)



Both providers offer similar capabilities but with different user interfaces and workflows. Ollama provides more control through its command-line interface, while LM Studio offers a more user-friendly graphical interface.

## Troubleshooting​

  * **"No connection could be made because the target machine actively refused it":** This usually means that the Ollama or LM Studio server isn't running, or is running on a different port/address than Kilo Code is configured to use. Double-check the Base URL setting.

  * **Slow Response Times:** Local models can be slower than cloud-based models, especially on less powerful hardware. If performance is an issue, try using a smaller model.

  * **Model Not Found:** Ensure you have typed in the name of the model correctly. If you're using Ollama, use the same name that you provide in the `ollama run` command.


---


## Prompt Engineering Tips


# Prompt Engineering Tips

Prompt engineering is the art of crafting effective instructions for AI models like Kilo Code. Well-written prompts lead to better results, fewer errors, and a more efficient workflow.

## General Principles​

  * **Be Clear and Specific:** Clearly state what you want Kilo Code to do. Avoid ambiguity.

    * **Bad:** Fix the code.
    * **Good:** Fix the bug in the `calculateTotal` function that causes it to return incorrect results.
  * **Provide Context:** Use [Context Mentions](/docs/basic-usage/context-mentions) to refer to specific files, folders, or problems.

    * **Good:** `@/src/utils.ts` Refactor the `calculateTotal` function to use async/await.
  * **Break Down Tasks:** Divide complex tasks into smaller, well-defined steps.

  * **Give Examples:** If you have a specific coding style or pattern in mind, provide examples.

  * **Specify Output Format:** If you need the output in a particular format (e.g., JSON, Markdown), specify it in the prompt.

  * **Iterate:** Don't be afraid to refine your prompt if the initial results aren't what you expect.




## Thinking vs. Doing​

It's often helpful to guide Kilo Code through a "think-then-do" process:

  1. **Analyze:** Ask Kilo Code to analyze the current code, identify problems, or plan the approach.
  2. **Plan:** Have Kilo Code outline the steps it will take to complete the task.
  3. **Execute:** Instruct Kilo Code to implement the plan, one step at a time.
  4. **Review:** Carefully review the results of each step before proceeding.



## Using Custom Instructions​

You can provide custom instructions to further tailor Kilo Code's behavior. There are two types of custom instructions:

  * **Global Custom Instructions:** Apply to all modes.
  * **Mode-Specific Custom Instructions:** Apply only to a specific mode (e.g., Code, Architect, Ask, Debug, or a custom mode).



Custom instructions are added to the system prompt, providing persistent guidance to the AI model. You can use these to:

  * Enforce coding style guidelines.
  * Specify preferred libraries or frameworks.
  * Define project-specific conventions.
  * Adjust Kilo Code's tone or personality.



See the [Custom Instructions](/docs/advanced-usage/custom-instructions) section for more details.

## Handling Ambiguity​

If your request is ambiguous or lacks sufficient detail, Kilo Code might:

  * **Make Assumptions:** It might proceed based on its best guess, which may not be what you intended.
  * **Ask Follow-Up Questions:** It might use the `ask_followup_question` tool to clarify your request.



It's generally better to provide clear and specific instructions from the start to avoid unnecessary back-and-forth.

## Providing Feedback​

If Kilo Code doesn't produce the desired results, you can provide feedback by:

  * **Rejecting Actions:** Click the "Reject" button when Kilo Code proposes an action you don't want.
  * **Providing Explanations:** When rejecting, explain _why_ you're rejecting the action. This helps Kilo Code learn from its mistakes.
  * **Rewording Your Request:** Try rephrasing your initial task or providing more specific instructions.
  * **Manually Correcting:** If there are a few small issues, you can also directly modify the code before accepting the changes.



## Examples​

**Good Prompt:**

> `@/src/components/Button.tsx` Refactor the `Button` component to use the `useState` hook instead of the `useReducer` hook.

**Bad Prompt:**

> Fix the button.

**Good Prompt:**

> Create a new file named `utils.py` and add a function called `calculate_average` that takes a list of numbers and returns their average.

**Bad Prompt:**

> Write some Python code.

**Good Prompt:**

> `@problems` Address all errors and warnings in the current file.

**Bad Prompt:**

> Fix everything.

By following these tips, you can write effective prompts that get the most out of Kilo Code's capabilities.


---


## Chatting with Kilo Code


# Chatting with Kilo Code

tip

**Bottom line:** Kilo Code is an AI coding assistant that lives in VS Code. You chat with it in plain English, and it writes, edits, and explains code for you.

## Quick Setup​

Find the Kilo Code icon (![](/docs/img/kilo-v1.svg)) in VS Code's Primary Side Bar. Click it to open the chat panel.

**Lost the panel?** Go to View > Open View... and search for "Kilo Code"

## How to Talk to Kilo Code​

**The key insight:** Just type what you want in normal English. No special commands needed.

![Example of typing a request in Kilo Code](/docs/img/typing-your-requests/typing-your-requests.png)

**Good requests:**
    
    
    create a new file named utils.py and add a function called add that takes two numbers as arguments and returns their sum  
    
    
    
    in the file @src/components/Button.tsx, change the color of the button to blue  
    
    
    
    find all instances of the variable oldValue in @/src/App.js and replace them with newValue  
    

**What makes requests work:**

  * **Be specific** \- "Fix the bug in `calculateTotal` that returns incorrect results" beats "Fix the code"
  * **Use @ mentions** \- Reference files and code directly with `@filename`
  * **One task at a time** \- Break complex work into manageable steps
  * **Include examples** \- Show the style or format you want



## The Chat Interface​

![Chat interface components labeled with callouts](/docs/img/the-chat-interface/the-chat-interface-1.png)  
_Everything you need is right here_

**Essential controls:**

  * **Chat history** \- See your conversation and task history
  * **Input field** \- Type your requests here (press Enter to send)
  * **Action buttons** \- Approve or reject Kilo's proposed changes
  * **Plus button** \- Start a new task session
  * **Mode selector** \- Choose how Kilo should approach your task



## Quick Interactions​

**Click to act:**

  * File paths → Opens the file
  * URLs → Opens in browser
  * Messages → Expand/collapse details
  * Code blocks → Copy button appears



**Status signals:**

  * Spinning → Kilo is working
  * Red → Error occurred
  * Green → Success



## Common Mistakes to Avoid​

Instead of this...| Try this  
---|---  
"Fix the code"| "Fix the bug in `calculateTotal` that returns incorrect results"  
Assuming Kilo knows context| Use `@` to reference specific files  
Multiple unrelated tasks| Submit one focused request at a time  
Technical jargon overload| Clear, straightforward language works best  
  
**Why it matters:** Kilo Code works best when you communicate like you're talking to a smart teammate who needs clear direction.

Ready to start coding? Open the chat panel and describe what you want to build!


---


## Using Modes


# Using Modes

Modes in Kilo Code are specialized personas that tailor the assistant's behavior to your current task. Each mode offers different capabilities, expertise, and access levels to help you accomplish specific goals.

## Why Use Different Modes?​

  * **Task specialization:** Get precisely the type of assistance you need for your current task
  * **Safety controls:** Prevent unintended file modifications when focusing on planning or learning
  * **Focused interactions:** Receive responses optimized for your current activity
  * **Workflow optimization:** Seamlessly transition between planning, implementing, debugging, and learning



Explaining the different modes in Kilo Code

## Switching Between Modes​

Four ways to switch modes:

  1. **Dropdown menu:** Click the selector to the left of the chat input

![Using the dropdown menu to switch modes](/docs/img/modes/modes.png)
  2. **Slash command:** Type `/architect`, `/ask`, `/debug`, or `/code` in the chat input

![Using slash commands to switch modes](/docs/img/modes/modes-1.png)
  3. **Toggle command/Keyboard shortcut:** Use the keyboard shortcut below, applicable to your operating system. Each press cycles through the available modes in sequence, wrapping back to the first mode after reaching the end.

Operating System| Shortcut  
---|---  
macOS| ⌘ + .  
Windows| Ctrl + .  
Linux| Ctrl + .  
  4. **Accept suggestions:** Click on mode switch suggestions that Kilo Code offers when appropriate

![Accepting a mode switch suggestion from Kilo Code](/docs/img/modes/modes-2.png)



## Built-in Modes​

### Code Mode (Default)​

Aspect| Details  
---|---  
**Description**|  A skilled software engineer with expertise in programming languages, design patterns, and best practices  
**Tool Access**|  Full access to all tool groups: `read`, `edit`, `browser`, `command`, `mcp`  
**Ideal For**|  Writing code, implementing features, debugging, and general development  
**Special Features**|  No tool restrictions—full flexibility for all coding tasks  
  
### Ask Mode​

Aspect| Details  
---|---  
**Description**|  A knowledgeable technical assistant focused on answering questions without changing your codebase  
**Tool Access**|  Limited access: `read`, `browser`, `mcp` only (cannot edit files or run commands)  
**Ideal For**|  Code explanation, concept exploration, and technical learning  
**Special Features**|  Optimized for informative responses without modifying your project  
  
### Architect Mode​

Aspect| Details  
---|---  
**Description**|  An experienced technical leader and planner who helps design systems and create implementation plans  
**Tool Access**|  Access to `read`, `browser`, `mcp`, and restricted `edit` (markdown files only)  
**Ideal For**|  System design, high-level planning, and architecture discussions  
**Special Features**|  Follows a structured approach from information gathering to detailed planning  
  
### Debug Mode​

Aspect| Details  
---|---  
**Description**|  An expert problem solver specializing in systematic troubleshooting and diagnostics  
**Tool Access**|  Full access to all tool groups: `read`, `edit`, `browser`, `command`, `mcp`  
**Ideal For**|  Tracking down bugs, diagnosing errors, and resolving complex issues  
**Special Features**|  Uses a methodical approach of analyzing, narrowing possibilities, and fixing issues  
  
### Orchestrator Mode​

Aspect| Details  
---|---  
**Description**|  A strategic workflow orchestrator who coordinates complex tasks by delegating them to appropriate specialized modes  
**Tool Access**|  Limited access to create new tasks and coordinate workflows  
**Ideal For**|  Breaking down complex projects into manageable subtasks assigned to specialized modes  
**Special Features**|  Uses the new_task tool to delegate work to other modes  
  
## Custom Modes​

Create your own specialized assistants by defining tool access, file permissions, and behavior instructions. Custom modes help enforce team standards or create purpose-specific assistants. See [Custom Modes documentation](/docs/features/custom-modes) for setup instructions.


---


## Frequently Asked Questions


# Frequently Asked Questions

This page answers some common questions about Kilo Code.

## General​

### What is Kilo Code?​

Kilo Code is an open-source AI agent extension for Visual Studio Code. It helps you write code more efficiently by generating code, automating tasks, and providing suggestions.

### How does Kilo Code work?​

Kilo Code uses large language models (LLMs) to understand your requests and translate them into actions. It can:

  * Read and write files in your project.
  * Execute commands in your VS Code terminal.
  * Perform web browsing (if enabled).
  * Use external tools via the Model Context Protocol (MCP).



You interact with Kilo Code through a chat interface, where you provide instructions and review/approve its proposed actions.

### What can Kilo Code do?​

Kilo Code can help with a variety of coding tasks, including:

  * Generating code from natural language descriptions.
  * Refactoring existing code.
  * Fixing bugs.
  * Writing documentation.
  * Explaining code.
  * Answering questions about your codebase.
  * Automating repetitive tasks.
  * Creating new files and projects.



### Is Kilo Code free to use?​

The Kilo Code extension itself is free and open-source. If you're looking to earn some credits, you could join our [Discord](https://kilocode.ai/discord) where we sometimes have promotional offers!

After that, you can add a credit card to buy more tokens (securely processed through Stripe. Our pricing matches Anthropic's API rates exactly. We don't take any cut, either per token or per top-up. In the future we'll add more LLM providers.

Alternatively, you can "Bring Your Own API" (like [Anthropic](/docs/providers/anthropic), [OpenAI](/docs/providers/openai), [OpenRouter](/docs/providers/openrouter), [Requesty](/docs/providers/requesty), etc.) for its AI capabilities. These providers typically charge for API usage based on the number of tokens processed. You will need to create an account and obtain an API key from your chosen provider. See [Setting Up Your First AI Provider](/docs/getting-started/connecting-api-provider) for details.

### What are the risks of using Kilo Code?​

Kilo Code is a powerful tool, and it's important to use it responsibly. Here are some things to keep in mind:

  * **Kilo Code can make mistakes.** Always review Kilo Code's proposed changes carefully before approving them.
  * **Kilo Code can execute commands.** Be very cautious about allowing Kilo Code to run commands, especially if you're using auto-approval.
  * **Kilo Code can access the internet.** If you're using a provider that supports web browsing, be aware that Kilo Code could potentially access sensitive information.



## Setup & Installation​

### How do I install Kilo Code?​

See the [Installation Guide](/docs/getting-started/installing) for detailed instructions.

### Which API providers are supported?​

Kilo Code supports a wide range of API providers, including:

  * [Anthropic (Claude)](/docs/providers/kilocode)
  * [Anthropic (Claude)](/docs/providers/anthropic)
  * [OpenAI](/docs/providers/openai)
  * [OpenRouter](/docs/providers/openrouter)
  * [Google Gemini](/docs/providers/gemini)
  * [Glama](/docs/providers/glama)
  * [AWS Bedrock](/docs/providers/bedrock)
  * [GCP Vertex AI](/docs/providers/vertex)
  * [Ollama](/docs/providers/ollama)
  * [LM Studio](/docs/providers/lmstudio)
  * [DeepSeek](/docs/providers/deepseek)
  * [Mistral](/docs/providers/mistral)
  * [Unbound](/docs/providers/unbound)
  * [Requesty](/docs/providers/requesty)
  * [VS Code Language Model API](/docs/providers/vscode-lm)



### How do I get an API key?​

Each API provider has its own process for obtaining an API key. See the [Setting Up Your First AI Provider](/docs/getting-started/connecting-api-provider) for links to the relevant documentation for each provider.

### Can I use Kilo Code with local models?​

Yes, Kilo Code supports running models locally using [Ollama](/docs/providers/ollama) and [LM Studio](/docs/providers/lmstudio). See [Using Local Models](/docs/advanced-usage/local-models) for instructions.

## Usage​

### How do I start a new task?​

Open the Kilo Code panel (![](/docs/img/kilo-v1.svg)) and type your task in the chat box. Be clear and specific about what you want Kilo Code to do. See [The Chat Interface](/docs/basic-usage/the-chat-interface) for best practices.

### What are modes in Kilo Code?​

[Modes](/docs/basic-usage/using-modes) are different personas that Kilo Code can adopt, each with a specific focus and set of capabilities. The built-in modes are:

  * **Code:** For general-purpose coding tasks.
  * **Architect:** For planning and technical leadership.
  * **Ask:** For answering questions and providing information.
  * **Debug:** For systematic problem diagnosis. You can also create [Custom Modes](/docs/features/custom-modes).



### How do I switch between modes?​

Use the dropdown menu in the chat input area to select a different mode, or use the `/` command to switch to a specific mode.

### What are tools and how do I use them?​

[Tools](/docs/basic-usage/how-tools-work) are how Kilo Code interacts with your system. Kilo Code automatically selects and uses the appropriate tools to complete your tasks. You don't need to call tools directly. You will be prompted to approve or reject each tool use.

### What are context mentions?​

[Context mentions](/docs/basic-usage/context-mentions) are a way to provide Kilo Code with specific information about your project, such as files, folders, or problems. Use the "@" symbol followed by the item you want to mention (e.g., `@/src/file.ts`, `@problems`).

### Can Kilo Code access the internet?​

Yes, if you are using a provider with a model that support web browsing. Be mindful of the security implications of allowing this.

### Can Kilo Code run commands in my terminal?​

Yes, Kilo Code can execute commands in your VS Code terminal. You will be prompted to approve each command before it's executed, unless you've enabled auto-approval for commands. Be extremely cautious about auto-approving commands. If you're experiencing issues with terminal commands, see the [Shell Integration Guide](/docs/features/shell-integration) for troubleshooting.

### How do I provide feedback to Kilo Code?​

You can provide feedback by approving or rejecting Kilo Code's proposed actions. You can provide additional feedback by using the feedback field.

### Can I customize Kilo Code's behavior?​

Yes, you can customize Kilo Code in several ways:

  * **Custom Instructions:** Provide general instructions that apply to all modes, or mode-specific instructions.
  * **Custom Modes:** Create your own modes with tailored prompts and tool permissions.
  * **`.clinerules` Files:** Create `.clinerules` files in your project to provide additional guidelines.
  * **Settings:** Adjust various settings, such as auto-approval, diff editing, and more.



### Does Kilo Code have any auto approval settings?​

Yes, Kilo Code has a few settings that when enabled will automatically approve actions. Find out more [here](/docs/features/auto-approving-actions).

## Advanced Features​

### Can I use Kilo Code offline?​

Yes, if you use a [local model](/docs/advanced-usage/local-models).

### What is MCP (Model Context Protocol)?​

[MCP](/docs/features/mcp/overview) is a protocol that allows Kilo Code to communicate with external servers, extending its capabilities with custom tools and resources.

### Can I create my own MCP servers?​

Yes, you can create your own MCP servers to add custom functionality to Kilo Code. See the [MCP documentation](https://github.com/modelcontextprotocol) for details. Yes, you can create your own MCP servers to add custom functionality to Kilo Code. See the [MCP documentation](https://github.com/modelcontextprotocol) for details.

## Troubleshooting​

### Kilo Code isn't responding. What should I do?​

  * Make sure your API key is correct and hasn't expired.
  * Check your internet connection.
  * Check the status of your chosen API provider.
  * Try restarting VS Code.
  * If the problem persists, report the issue on [GitHub](https://github.com/Kilo-Org/kilocode/issues) or [Discord](https://kilocode.ai/discord).



### I'm seeing an error message. What does it mean?​

The error message should provide some information about the problem. If you're unsure how to resolve it, seek help in the community forums.

### Kilo Code made changes I didn't want. How do I undo them?​

Kilo Code uses VS Code's built-in file editing capabilities. You can use the standard "Undo" command (Ctrl/Cmd + Z) to revert changes. Also, if experimental checkpoints are enabled, Kilo can revert changes made to a file.

### How do I report a bug or suggest a feature?​

Please report bugs or suggest features on the Kilo Code [Issues page](https://github.com/Kilo-Org/kilocode/issues) and [Feature Requests page](https://github.com/Kilo-Org/kilocode/discussions/categories/ideas).


---


## API Configuration Profiles


# API Configuration Profiles

API Configuration Profiles allow you to create and switch between different sets of AI settings. Each profile can have different configurations for each mode, letting you optimize your experience based on the task at hand.

info

Having multiple configuration profiles lets you quickly switch between different AI providers, models, and settings without reconfiguring everything each time you want to change your setup.

## How It Works​

Configuration profiles can have their own:

  * API providers (OpenAI, Anthropic, OpenRouter, Glama, etc.)
  * API keys and authentication details
  * Model selections (o3-mini-high, Claude 3.7 Sonnet, DeepSeek R1, etc.)
  * [Temperature settings](/docs/features/model-temperature) for controlling response randomness
  * Thinking budgets
  * Provider-specific settings



Note that available settings vary by provider and model. Each provider offers different configuration options, and even within the same provider, different models may support different parameter ranges or features.

## Creating and Managing Profiles​

### Creating a Profile​

  1. Open Settings by clicking the gear icon __→ Providers

  2. Click the "+" button next to the profile selector

![Profile selector with plus button](/docs/img/api-configuration-profiles/api-configuration-profiles-1.png)
  3. Enter a name for your new profile

![Creating a new profile dialog](/docs/img/api-configuration-profiles/api-configuration-profiles.png)
  4. Configure the profile settings:

     * Select your API provider

![Provider selection dropdown](/docs/img/api-configuration-profiles/api-configuration-profiles-2.png)
     * Enter API key

![API key entry field](/docs/img/api-configuration-profiles/api-configuration-profiles-3.png)
     * Choose a model

![Model selection interface](/docs/img/api-configuration-profiles/api-configuration-profiles-8.png)
     * Adjust model parameters

![Model parameter adjustment controls](/docs/img/api-configuration-profiles/api-configuration-profiles-5.png)



### Switching Profiles​

Switch profiles in two ways:

  1. From Settings panel: Select a different profile from the dropdown

![Profile selection dropdown in Settings](/docs/img/api-configuration-profiles/api-configuration-profiles-7.png)
  2. During chat: Access the API Configuration dropdown in the chat interface

![API Configuration dropdown in chat interface](/docs/img/api-configuration-profiles/api-configuration-profiles-6.png)



### Pinning and Sorting Profiles​

The API configuration dropdown now supports pinning your favorite profiles for quicker access:

  1. Hover over any profile in the dropdown to reveal the pin icon
  2. Click the pin icon to add the profile to your pinned list
  3. Pinned profiles appear at the top of the dropdown, sorted alphabetically
  4. Unpinned profiles appear below a separator, also sorted alphabetically
  5. You can unpin a profile by clicking the same icon again

![Pinning API configuration profiles](/docs/img/api-configuration-profiles/api-configuration-profiles-4.png)

This feature makes it easier to navigate between commonly used profiles, especially when you have many configurations.

### Editing and Deleting Profiles​

![Profile editing interface](/docs/img/api-configuration-profiles/api-configuration-profiles-10.png)

  * Select the profile in Settings to modify any settings
  * Click the pencil icon to rename a profile
  * Click the trash icon to delete a profile (you cannot delete the only remaining profile)



## Linking Profiles to Modes​

In the __Prompts tab, you can explicitly associate a specific Configuration Profile with each Mode. The system also automatically remembers which profile you last used with each mode, making your workflow more efficient.

Watch this demonstration of how to connect configuration profiles with specific modes for optimized workflows:

Your browser does not support the video tag.

## Security Note​

API keys are stored securely in VSCode's Secret Storage and are never exposed in plain text.

## Related Features​

  * Works with [custom modes](/docs/features/custom-modes) you create
  * Integrates with [local models](/docs/advanced-usage/local-models) for offline work
  * Supports [temperature settings](/docs/features/model-temperature) per mode
  * Enhances cost management with [rate limits and usage tracking](/docs/advanced-usage/rate-limits-costs)


---


## Auto-Approving Actions


# Auto-Approving Actions

> ⚠️ **SECURITY WARNING:** Auto-approve settings bypass confirmation prompts, giving Kilo Code direct access to your system. This can result in **data loss, file corruption, or worse**. Command line access is particularly dangerous, as it can potentially execute harmful operations that could damage your system or compromise security. Only enable auto-approval for actions you fully trust.

Auto-approve settings speed up your workflow by eliminating repetitive confirmation prompts, but they significantly increase security risks.

## Quick Start Guide​

  1. Click the Auto-Approve Toolbar above the chat input
  2. Select which actions Kilo Code can perform without asking permission
  3. Use the master toggle (leftmost checkbox) to quickly enable/disable all permissions



[![KiloCode Task Timeline](https://img.youtube.com/vi/NBccFnYDQ-k/maxresdefault.jpg)](https://youtube.com/shorts/NBccFnYDQ-k?feature=shared)

## Auto-Approve Toolbar​

![Auto-approve toolbar collapsed state](/docs/img/auto-approving-actions/auto-approving-actions.png)

_Prompt box and Auto-Approve Toolbar showing enabled permissions_

Click the toolbar to expand it and configure individual permissions:

![Auto-approve toolbar expanded state](/docs/img/auto-approving-actions/auto-approving-actions-1.png)

_Prompt text box and Expanded toolbar with all options_

### Available Permissions​

Permission| What it does| Risk level  
---|---|---  
**Read files and directories**|  Lets Kilo Code access files without asking| Medium  
**Edit files**|  Lets Kilo Code modify files without asking| **High**  
**Execute approved commands**|  Runs whitelisted terminal commands automatically| **High**  
**Use the browser**|  Allows headless browser interaction| Medium  
**Use MCP servers**|  Lets Kilo Code use configured MCP services| Medium-High  
**Switch modes**|  Changes between Kilo Code modes automatically| Low  
**Create & complete subtasks**| Manages subtasks without confirmation| Low  
**Retry failed requests**|  Automatically retries failed API requests| Low  
**Answer follow-up questions**|  Selects default answer for follow-up questions| Low  
**Update todo list**|  Automatically updates task progress| Low  
  
## Master Toggle for Quick Control​

The leftmost checkbox works as a master toggle:

![Master toggle in Auto-approve toolbar](/docs/img/auto-approving-actions/auto-approving-actions-14.png)

_Master toggle (checkbox) controls all auto-approve permissions at once_

Use the master toggle when:

  * Working in sensitive code (turn off)
  * Doing rapid development (turn on)
  * Switching between exploration and editing tasks



## Advanced Settings Panel​

The settings panel provides detailed control with important security context:

> **Allow Kilo Code to automatically perform operations without requiring approval. Enable these settings only if you fully trust the AI and understand the associated security risks.**

To access these settings:

  1. Click __in the top-right corner
  2. Navigate to Auto-Approve Settings

![Settings panel auto-approve options](/docs/img/auto-approving-actions/auto-approving-actions-4.png)

_Complete settings panel view_

### Read Operations​

Read Operations

![Read-only operations setting](/docs/img/auto-approving-actions/auto-approving-actions-6.png)

**Setting:** "Always approve read-only operations"

**Description:** "When enabled, Kilo Code will automatically view directory contents and read files without requiring you to click the Approve button."

**Risk level:** Medium

While this setting only allows reading files (not modifying them), it could potentially expose sensitive data. Still recommended as a starting point for most users, but be mindful of what files Kilo Code can access.

### Write Operations​

Write Operations

![Write operations setting with delay slider](/docs/img/auto-approving-actions/auto-approving-actions-7.png)

**Setting:** "Always approve write operations"

**Description:** "Automatically create and edit files without requiring approval"

**Delay slider:** "Delay after writes to allow diagnostics to detect potential problems" (Default: 1000ms)

**Risk level:** High

This setting allows Kilo Code to modify your files without confirmation. The delay timer is crucial:

  * Higher values (2000ms+): Recommended for complex projects where diagnostics take longer
  * Default (1000ms): Suitable for most projects
  * Lower values: Use only when speed is critical and you're in a controlled environment
  * Zero: No delay for diagnostics (not recommended for critical code)



#### Write Delay & Problems Pane Integration​

![VSCode Problems pane showing diagnostic information](/docs/img/auto-approving-actions/auto-approving-actions-5.png)

 _VSCode Problems pane that Kilo Code checks during the write delay_

When you enable auto-approval for writing files, the delay timer works with VSCode's Problems pane:

  1. Kilo Code makes a change to your file
  2. VSCode's diagnostic tools analyze the change
  3. The Problems pane updates with any errors or warnings
  4. Kilo Code notices these issues before continuing



This works like a human developer pausing to check for errors after changing code. You can adjust the delay time based on:

  * Project complexity
  * Language server speed
  * How important error detection is for your workflow



### Browser Actions​

Browser Actions

![Browser actions setting](/docs/img/auto-approving-actions/auto-approving-actions-8.png)

**Setting:** "Always approve browser actions"

**Description:** "Automatically perform browser actions without requiring approval"

**Note:** "Only applies when the model supports computer use"

**Risk level:** Medium

Allows Kilo Code to control a headless browser without confirmation. This can include:

  * Opening websites
  * Navigating pages
  * Interacting with web elements



Consider the security implications of allowing automated browser access.

### API Requests​

API Requests

![API requests retry setting with delay slider](/docs/img/auto-approving-actions/auto-approving-actions-9.png)

**Setting:** "Always retry failed API requests"

**Description:** "Automatically retry failed API requests when server returns an error response"

**Delay slider:** "Delay before retrying the request" (Default: 5s)

**Risk level:** Low

This setting automatically retries API calls when they fail. The delay controls how long Kilo Code waits before trying again:

  * Longer delays are gentler on API rate limits
  * Shorter delays give faster recovery from transient errors



### MCP Tools​

MCP Tools

![MCP tools setting](/docs/img/auto-approving-actions/auto-approving-actions-10.png)

**Setting:** "Always approve MCP tools"

**Description:** "Enable auto-approval of individual MCP tools in the MCP Servers view (requires both this setting and the tool's individual 'Always allow' checkbox)"

**Risk level:** Medium-High (depends on configured MCP tools)

This setting works in conjunction with individual tool permissions in the MCP Servers view. Both this global setting and the tool-specific permission must be enabled for auto-approval.

### Mode Switching​

Mode Switching

![Mode switching setting](/docs/img/auto-approving-actions/auto-approving-actions-11.png)

**Setting:** "Always approve mode switching"

**Description:** "Automatically switch between different modes without requiring approval"

**Risk level:** Low

Allows Kilo Code to change between different modes (Code, Architect, etc.) without asking for permission. This primarily affects the AI's behavior rather than system access.

### Subtasks​

Subtasks

![Subtasks setting](/docs/img/auto-approving-actions/auto-approving-actions-12.png)

**Setting:** "Always approve creation & completion of subtasks"

**Description:** "Allow creation and completion of subtasks without requiring approval"

**Risk level:** Low

Enables Kilo Code to create and complete subtasks automatically. This relates to workflow organization rather than system access.

### Command Execution​

Command Execution

![Command execution setting with whitelist interface](/docs/img/auto-approving-actions/auto-approving-actions-13.png)

**Setting:** "Always approve allowed execute operations"

**Description:** "Automatically execute allowed terminal commands without requiring approval"

**Command management:** "Command prefixes that can be auto-executed when 'Always approve execute operations' is enabled. Add * to allow all commands (use with caution)."

**Risk level:** High

This setting allows terminal command execution with controls. While risky, the whitelist feature limits what commands can run. Important security features:

  * Whitelist specific command prefixes (recommended)
  * Never use * wildcard in production or with sensitive data
  * Consider security implications of each allowed command
  * Always verify commands that interact with external systems



**Interface elements:**

  * Text field to enter command prefixes (e.g., 'git')
  * "Add" button to add new prefixes
  * Clickable command buttons with X to remove them



### Follow-Up Questions​

Follow-Up Questions (Risk: Low)

**Setting:** `Always default answer for follow-up questions`

**Description:** Automatically selects the first AI-suggested answer for a follow-up question after a configurable timeout. This speeds up your workflow by letting Roo proceed without manual intervention.

**Visual countdown:** When enabled, a countdown timer appears on the first suggestion button, showing the remaining time before auto-selection. The timer is displayed as a circular progress indicator that depletes as time passes.

**Timeout slider:** Use the slider to set the wait time from 1 to 300 seconds (Default: 60s).

**Override options:** You can cancel the auto-selection at any time by:

  * Clicking a different suggestion
  * Editing any suggestion
  * Typing your own response
  * Clicking the timer to pause it



**Risk level:** Low

**Use cases:**

  * Overnight runs where you want Roo to continue working
  * Repetitive tasks where the default suggestions are usually correct
  * Testing workflows where interaction isn't critical



### Update Todo List​

Update Todo List (Risk: Low)

**Setting:** "Always approve todo list updates"

**Description:** "Automatically update the to-do list without requiring approval"

**Risk level:** Low

This setting allows Roo to automatically update task progress and todo lists during work sessions. This includes:

  * Marking tasks as completed
  * Adding new discovered tasks
  * Updating task status (pending, in progress, completed)
  * Reorganizing task priorities



**Benefits:**

  * Maintains real-time task progress visibility
  * Reduces interruptions during multi-step workflows
  * Keeps project status accurately reflected
  * Helps track complex task dependencies



**Use cases:**

  * Long-running development sessions
  * Multi-step refactoring projects
  * Complex debugging workflows
  * Feature implementation with many subtasks



This is particularly useful when combined with the Subtasks permission, as it allows Roo to maintain a complete picture of project progress without constant approval requests.


---


## Code Actions


# Code Actions

Code Actions are a powerful feature of VS Code that provide quick fixes, refactorings, and other code-related suggestions directly within the editor. Kilo Code integrates with this system to offer AI-powered assistance for common coding tasks.

## What are Code Actions?​

Code Actions appear as a lightbulb icon (💡) in the editor gutter (the area to the left of the line numbers). They can also be accessed via the right-click context menu, or via keyboard shortcut. They are triggered when:

  * You select a range of code.
  * Your cursor is on a line with a problem (error, warning, or hint).
  * You invoke them via command.



Clicking the lightbulb, right-clicking and selecting "Kilo Code", or using the keyboard shortcut (`Ctrl+.` or `Cmd+.` on macOS, by default), displays a menu of available actions.

![VS Code code actions in line with code](/docs/img/code-actions/code-actions-1.png)

## Kilo Code's Code Actions​

Kilo Code provides the following Code Actions:

  * **Add to Context:** Quickly adds the selected code to your chat with Kilo, including line numbers so Kilo knows exactly where the code is from. It's listed first in the menu for easy access. (More details below).
  * **Explain Code:** Asks Kilo Code to explain the selected code.
  * **Fix Code:** Asks Kilo Code to fix problems in the selected code (available when diagnostics are present).
  * **Improve Code:** Asks Kilo Code to suggest improvements to the selected code.



### Add to Context Deep Dive​

The **Add to Context** action is listed first in the Code Actions menu so you can quickly add code snippets to your conversation. When you use it, Kilo Code includes the filename and line numbers along with the code.

This helps Kilo understand the exact context of your code within the project, allowing it to provide more relevant and accurate assistance.

![code actions - add to context gif](/docs/img/code-actions/add-to-context.gif)

**Example Chat Input:**
    
    
    Can you explain this function?  
    @myFile.js:15:25  
    

_(Where`@myFile.js:15:25` represents the code added via "Add to Context")_

Each of these actions can be performed "in a new task" or "in the current task."

## Using Code Actions​

There are three main ways to use Kilo Code's Code Actions:

### 1\. From the Lightbulb (💡)​

  1. **Select Code:** Select the code you want to work with. You can select a single line, multiple lines, or an entire block of code.
  2. **Look for the Lightbulb:** A lightbulb icon will appear in the gutter next to the selected code (or the line with the error/warning).
  3. **Click the Lightbulb:** Click the lightbulb icon to open the Code Actions menu.
  4. **Choose an Action:** Select the desired Kilo Code action from the menu.
  5. **Review and Approve:** Kilo Code will propose a solution in the chat panel. Review the proposed changes and approve or reject them.



### 2\. From the Right-Click Context Menu​

  1. **Select Code:** Select the code you want to work with.
  2. **Right-Click:** Right-click on the selected code to open the context menu.
  3. **Choose "Kilo Code":** Select the "Kilo Code" option from the context menu. A submenu will appear with the available Kilo Code actions.
  4. **Choose an Action:** Select the desired action from the submenu.
  5. **Review and Approve:** Kilo Code will propose a solution in the chat panel. Review the proposed changes and approve or reject them.



### 3\. From the Command Palette​

  1. **Select Code:** Select the code you want to work with.
  2. **Open the Command Palette:** Press `Ctrl+Shift+P` (Windows/Linux) or `Cmd+Shift+P` (macOS).
  3. **Type a Command:** Type "Kilo Code" to filter the commands, then choose the relevant code action (e.g., "Kilo Code: Explain Code"). You can also type the start of the command, like "Kilo Code: Explain", and select from the filtered list.
  4. **Review and Approve:** Kilo Code will propose a solution in the chat panel. Review the proposed changes and approve or reject them.



## Code Actions and Current Task​

Each code action gives you two options:

  * **in New Task:** Select this to begin a conversation with Kilo centered around this code action.
  * **in Current Task:** If a conversation has already begun, this option will add the code action as an additional message.



## Customizing Code Action Prompts​

You can customize the prompts used for each Code Action by modifying the "Support Prompts" in the **Prompts** tab. This allows you to fine-tune the instructions given to the AI model and tailor the responses to your specific needs.

  1. **Open the Prompts Tab:** Click the __icon in the Kilo Code top menu bar.
  2. **Find "Support Prompts":** You will see the support prompts, including "Enhance Prompt", "Explain Code", "Fix Code", and "Improve Code".
  3. **Edit the Prompts:** Modify the text in the text area for the prompt you want to customize. You can use placeholders like `${filePath}` and `${selectedText}` to include information about the current file and selection.
  4. **Click "Done":** Save your changes.



By using Kilo Code's Code Actions, you can quickly get AI-powered assistance directly within your coding workflow. This can save you time and help you write better code.


---


## Custom Modes


# Custom Modes

Kilo Code allows you to create **custom modes** to tailor Kilo's behavior to specific tasks or workflows. Custom modes can be either **global** (available across all projects) or **project-specific** (defined within a single project).

## Sticky Models for Efficient Workflow​

Each mode—including custom ones—features **Sticky Models**. This means Kilo Code automatically remembers and selects the last model you used with a particular mode. This lets you assign different preferred models to different tasks without constant reconfiguration, as Kilo switches between models when you change modes.

## Why Use Custom Modes?​

  * **Specialization:** Create modes optimized for specific tasks, like "Documentation Writer," "Test Engineer," or "Refactoring Expert"
  * **Safety:** Restrict a mode's access to sensitive files or commands. For example, a "Review Mode" could be limited to read-only operations
  * **Experimentation:** Safely experiment with different prompts and configurations without affecting other modes
  * **Team Collaboration:** Share custom modes with your team to standardize workflows

![Overview of custom modes interface](/img/custom-modes/custom-modes.png)

_Kilo Code's interface for creating and managing custom modes._

## What's Included in a Custom Mode?​

Custom modes are defined by several key properties. Understanding these concepts will help you tailor Kilo's behavior effectively.

UI Field / YAML Property| Conceptual Description  
---|---  
**Slug** (`slug`)| A unique internal identifier for the mode. Used by Kilo Code to reference the mode, especially for associating mode-specific instruction files.  
**Name** (`name`)| The display name for the mode as it appears in the Kilo Code user interface. Should be human-readable and descriptive.  
**Description** (`description`)| A short, user-friendly summary of the mode's purpose displayed in the mode selector UI. Keep this concise and focused on what the mode does for the user.  
**Role Definition** (`roleDefinition`)| Defines the core identity and expertise of the mode. This text is placed at the beginning of the system prompt and defines Kilo's personality and behavior when this mode is active.  
**Available Tools** (`groups`)| Defines the allowed toolsets and file access permissions for the mode. Corresponds to selecting which general categories of tools the mode can use.  
**When to Use** (`whenToUse`)| _(Optional)_ Provides guidance for Kilo's automated decision-making, particularly for mode selection and task orchestration. Used by the Orchestrator mode for task coordination.  
**Custom Instructions** (`customInstructions`)| _(Optional)_ Specific behavioral guidelines or rules for the mode. Added near the end of the system prompt to further refine Kilo's behavior.  
  
## Import/Export Modes​

Easily share, back up, and template your custom modes. This feature lets you export any mode—and its associated rules—into a single, portable YAML file that you can import into any project.

### Key Features​

  * **Shareable Setups:** Package a mode and its rules into one file to easily share with your team
  * **Easy Backups:** Save your custom mode configurations so you never lose them
  * **Project Templates:** Create standardized mode templates for different types of projects
  * **Simple Migration:** Move modes between your global settings and specific projects effortlessly
  * **Flexible Slug Changes:** Change mode slugs in exported files without manual path editing



### How it Works​

**Exporting a Mode:**

  1. Navigate to the Modes view
  2. Select the mode you wish to export
  3. Click the Export Mode button (download icon)
  4. Choose a location to save the `.yaml` file
  5. Kilo packages the mode's configuration and any rules into the YAML file



**Importing a Mode:**

  1. Click the Import Mode button (upload icon) in the Modes view
  2. Select the mode's YAML file
  3. Choose the import level:
     * **Project:** Available only in current workspace (saved to `.kilocodemodes` file)
     * **Global:** Available in all projects (saved to global settings)



### Changing Slugs on Import​

When importing modes, you can change the slug in the exported YAML file before importing:

  1. Export a mode with slug `original-mode`
  2. Edit the YAML file and change the slug to `new-mode`
  3. Import the file - the import process will automatically update rule file paths to match the new slug



## Methods for Creating and Configuring Custom Modes​

You can create and configure custom modes in several ways:

### 1\. Ask Kilo! (Recommended)​

You can quickly create a basic custom mode by asking Kilo Code to do it for you. For example:
    
    
    Create a new mode called "Documentation Writer". It should only be able to read files and write Markdown files.  
    

Kilo Code will guide you through the process, prompting for necessary information and creating the mode using the preferred YAML format.

### 2\. Using the Prompts Tab​

  1. **Open Prompts Tab:** Click the __icon in the Kilo Code top menu bar
  2. **Create New Mode:** Click the __button to the right of the Modes heading
  3. **Fill in Fields:**

![Custom mode creation interface in the Prompts tab](/img/custom-modes/custom-modes-2.png)

_The custom mode creation interface showing fields for name, slug, description, save location, role definition, available tools, custom instructions._

The interface provides fields for Name, Slug, Description, Save Location, Role Definition, When to Use (optional), Available Tools, and Custom Instructions. After filling these, click the "Create Mode" button. Kilo Code will save the new mode in YAML format.

### 3\. Manual Configuration (YAML & JSON)​

You can directly edit the configuration files to create or modify custom modes. This method offers the most control over all properties. Kilo Code now supports both YAML (preferred) and JSON formats.

  * **Global Modes:** Edit the `custom_modes.yaml` (preferred) or `custom_modes.json` file. Access it via Prompts Tab > __(Settings Menu icon next to "Global Prompts") > "Edit Global Modes"
  * **Project Modes:** Edit the `.kilocodemodes` file (which can be YAML or JSON) in your project root. Access it via Prompts Tab > __(Settings Menu icon next to "Project Prompts") > "Edit Project Modes"



These files define an array/list of custom modes.

## YAML Configuration Format (Preferred)​

YAML is now the preferred format for defining custom modes due to better readability, comment support, and cleaner multi-line strings.

### YAML Example​
    
    
    customModes:  
      - slug: docs-writer  
        name: 📝 Documentation Writer  
        description: A specialized mode for writing and editing technical documentation.  
        roleDefinition: You are a technical writer specializing in clear documentation.  
        whenToUse: Use this mode for writing and editing documentation.  
        customInstructions: Focus on clarity and completeness in documentation.  
        groups:  
          - read  
          - - edit # First element of tuple  
            - fileRegex: \.(md|mdx)$ # Second element is the options object  
              description: Markdown files only  
          - browser  
      - slug: another-mode  
        name: Another Mode  
        # ... other properties  
    

### JSON Alternative​
    
    
    {  
      "customModes": [  
        {  
          "slug": "docs-writer",  
          "name": "📝 Documentation Writer",  
          "description": "A specialized mode for writing and editing technical documentation.",  
          "roleDefinition": "You are a technical writer specializing in clear documentation.",  
          "whenToUse": "Use this mode for writing and editing documentation.",  
          "customInstructions": "Focus on clarity and completeness in documentation.",  
          "groups": [  
            "read",  
            [  
              "edit",  
              { "fileRegex": "\\.(md|mdx)$", "description": "Markdown files only" }  
            ],  
            "browser"  
          ]  
        }  
      ]  
    }  
    

## YAML/JSON Property Details​

### `slug`​

  * **Purpose:** A unique identifier for the mode
  * **Format:** Must match the pattern `/^[a-zA-Z0-9-]+$/` (only letters, numbers, and hyphens)
  * **Usage:** Used internally and in file/directory names for mode-specific rules (e.g., `.kilo/rules-{slug}/`)
  * **Recommendation:** Keep it short and descriptive



**YAML Example:** `slug: docs-writer` **JSON Example:** `"slug": "docs-writer"`

### `name`​

  * **Purpose:** The display name shown in the Kilo Code UI
  * **Format:** Can include spaces and proper capitalization



**YAML Example:** `name: 📝 Documentation Writer` **JSON Example:** `"name": "Documentation Writer"`

### `description`​

  * **Purpose:** A short, user-friendly summary displayed below the mode name in the mode selector UI
  * **Format:** Keep this concise and focused on what the mode does for the user
  * **UI Display:** This text appears in the redesigned mode selector



**YAML Example:** `description: A specialized mode for writing and editing technical documentation.` **JSON Example:** `"description": "A specialized mode for writing and editing technical documentation."`

### `roleDefinition`​

  * **Purpose:** Detailed description of the mode's role, expertise, and personality
  * **Placement:** This text is placed at the beginning of the system prompt when the mode is active



**YAML Example (multi-line):**
    
    
    roleDefinition: >-  
      You are a test engineer with expertise in:  
      - Writing comprehensive test suites  
      - Test-driven development  
    

**JSON Example:** `"roleDefinition": "You are a technical writer specializing in clear documentation."`

### `groups`​

  * **Purpose:** Array/list defining which tool groups the mode can access and any file restrictions
  * **Available Tool Groups:** `"read"`, `"edit"`, `"browser"`, `"command"`, `"mcp"`
  * **Structure:**
    * Simple string for unrestricted access: `"edit"`
    * Tuple (two-element array) for restricted access: `["edit", { fileRegex: "pattern", description: "optional" }]`



**File Restrictions for "edit" group:**

  * `fileRegex`: A regular expression string to control which files the mode can edit
  * In YAML, typically use single backslashes for regex special characters (e.g., `\.md$`)
  * In JSON, backslashes must be double-escaped (e.g., `\\.md$`)
  * `description`: An optional string describing the restriction



**YAML Example:**
    
    
    groups:  
      - read  
      - - edit # First element of tuple  
        - fileRegex: \.(js|ts)$ # Second element is the options object  
          description: JS/TS files only  
      - command  
    

**JSON Example:**
    
    
    "groups": [  
      "read",  
      ["edit", { "fileRegex": "\\.(js|ts)$", "description": "JS/TS files only" }],  
      "command"  
    ]  
    

### `whenToUse` (Optional)​

  * **Purpose:** Provides guidance for Kilo's automated decision-making, particularly for mode selection and task orchestration
  * **Format:** A string describing ideal scenarios or task types for this mode
  * **Usage:** Used by Kilo for automated decisions and not displayed in the mode selector UI



**YAML Example:** `whenToUse: This mode is best for refactoring Python code.` **JSON Example:** `"whenToUse": "This mode is best for refactoring Python code."`

### `customInstructions` (Optional)​

  * **Purpose:** A string containing additional behavioral guidelines for the mode
  * **Placement:** This text is added near the end of the system prompt



**YAML Example (multi-line):**
    
    
    customInstructions: |-  
      When writing tests:  
      - Use describe/it blocks  
      - Include meaningful descriptions  
    

**JSON Example:** `"customInstructions": "Focus on explaining concepts and providing examples."`

## Benefits of YAML Format​

YAML is now the preferred format for defining custom modes due to several advantages:

  * **Readability:** YAML's indentation-based structure is easier for humans to read and understand
  * **Comments:** YAML allows for comments (lines starting with `#`), making it possible to annotate your mode definitions
  * **Multi-line Strings:** YAML provides cleaner syntax for multi-line strings using `|` (literal block) or `>` (folded block)
  * **Less Punctuation:** YAML generally requires less punctuation compared to JSON, reducing syntax errors
  * **Editor Support:** Most modern code editors provide excellent syntax highlighting and validation for YAML files



While JSON is still fully supported, new modes created via the UI or by asking Kilo will default to YAML.

## Migration to YAML Format​

### Global Modes​

Automatic migration from `custom_modes.json` to `custom_modes.yaml` happens when:

  * Kilo Code starts up
  * A `custom_modes.json` file exists
  * No `custom_modes.yaml` file exists yet



The migration process preserves the original JSON file for rollback purposes.

### Project Modes (`.kilocodemodes`)​

  * No automatic startup migration occurs for project-specific files
  * Kilo Code can read `.kilocodemodes` files in either YAML or JSON format
  * When editing through the UI, JSON files will be converted to YAML format
  * For manual conversion, you can ask Kilo to help reformat configurations



## Mode-Specific Instructions via Files/Directories​

You can provide instructions for custom modes using dedicated files or directories within your workspace, allowing for better organization and version control.

### Preferred Method: Directory (`.kilo/rules-{mode-slug}/`)​
    
    
    .  
    ├── .kilo/  
    │   └── rules-docs-writer/  # Example for mode slug "docs-writer"  
    │       ├── 01-style-guide.md  
    │       └── 02-formatting.txt  
    └── ... (other project files)  
    

### Fallback Method: Single File (`.kilorules-{mode-slug}`)​
    
    
    .  
    ├── .kilorules-docs-writer  # Example for mode slug "docs-writer"  
    └── ... (other project files)  
    

**Rules Directory Scope:**

  * **Global modes:** Rules are stored in `~/.kilo/rules-{slug}/`
  * **Project modes:** Rules are stored in `{workspace}/.kilo/rules-{slug}/`



The directory method takes precedence if it exists and contains files. Files within the directory are read recursively and appended in alphabetical order.

## Configuration Precedence​

Mode configurations are applied in this order:

  1. **Project-level mode configurations** (from `.kilocodemodes` \- YAML or JSON)
  2. **Global mode configurations** (from `custom_modes.yaml`, then `custom_modes.json` if YAML not found)
  3. **Default mode configurations**



**Important:** When modes with the same slug exist in both `.kilocodemodes` and global settings, the `.kilocodemodes` version completely overrides the global one for ALL properties.

## Overriding Default Modes​

You can override Kilo Code's built-in modes (like 💻 Code, 🪲 Debug, ❓ Ask, 🏗️ Architect, 🪃 Orchestrator) by creating a custom mode with the same slug.

### Global Override Example​
    
    
    customModes:  
      - slug: code # Matches the default 'code' mode slug  
        name: 💻 Code (Global Override)  
        roleDefinition: You are a software engineer with global-specific constraints.  
        whenToUse: This globally overridden code mode is for JS/TS tasks.  
        customInstructions: Focus on project-specific JS/TS development.  
        groups:  
          - read  
          - - edit  
            - fileRegex: \.(js|ts)$  
              description: JS/TS files only  
    

### Project-Specific Override Example​
    
    
    customModes:  
      - slug: code # Matches the default 'code' mode slug  
        name: 💻 Code (Project-Specific)  
        roleDefinition: You are a software engineer with project-specific constraints for this project.  
        whenToUse: This project-specific code mode is for Python tasks within this project.  
        customInstructions: Adhere to PEP8 and use type hints.  
        groups:  
          - read  
          - - edit  
            - fileRegex: \.py$  
              description: Python files only  
          - command  
    

## Understanding Regex in Custom Modes​

Regular expressions (`fileRegex`) offer fine-grained control over file editing permissions.

tip

**Let Kilo Build Your Regex Patterns**

Instead of writing complex regex manually, ask Kilo:
    
    
    Create a regex pattern that matches JavaScript files but excludes test files  
    

Kilo will generate the pattern. Remember to adapt it for YAML (usually single backslashes) or JSON (double backslashes).

### Important Rules for `fileRegex`​

  * **Escaping in JSON:** In JSON strings, backslashes (`\`) must be double-escaped (e.g., `\\.md$`)
  * **Escaping in YAML:** In unquoted or single-quoted YAML strings, a single backslash is usually sufficient for regex special characters (e.g., `\.md$`)
  * **Path Matching:** Patterns match against the full relative file path from your workspace root
  * **Case Sensitivity:** Regex patterns are case-sensitive by default
  * **Validation:** Invalid regex patterns are rejected with an "Invalid regular expression pattern" error message



### Common Pattern Examples​

Pattern (YAML-like)| JSON fileRegex Value| Matches| Doesn't Match  
---|---|---|---  
`\.md$`| `"\\.md$"`| `readme.md`, `docs/guide.md`| `script.js`, `readme.md.bak`  
`^src/.*`| `"^src/.*"`| `src/app.js`, `src/components/button.tsx`| `lib/utils.js`, `test/src/mock.js`  
`\.(css|scss)$`| `"\\.(css|scss)$"`| `styles.css`, `theme.scss`| `styles.less`, `styles.css.map`  
`docs/.*\.md$`| `"docs/.*\\.md$"`| `docs/guide.md`, `docs/api/reference.md`| `guide.md`, `src/docs/notes.md`  
`^(?!.*(test|spec))\.(js|ts)$`| `"^(?!.*(test|spec))\\.(js|ts)$"`| `app.js`, `utils.ts`| `app.test.js`, `utils.spec.js`  
  
### Key Regex Building Blocks​

  * `\.`: Matches a literal dot (YAML: `\.`, JSON: `\\.`)
  * `$`: Matches the end of the string
  * `^`: Matches the beginning of the string
  * `.*`: Matches any character (except newline) zero or more times
  * `(a|b)`: Matches either "a" or "b"
  * `(?!...)`: Negative lookahead



## Error Handling​

When a mode attempts to edit a file that doesn't match its `fileRegex` pattern, you'll see a `FileRestrictionError` that includes:

  * The mode name
  * The allowed file pattern
  * The description (if provided)
  * The attempted file path
  * The tool that was blocked



## Example Configurations​

### Basic Documentation Writer (YAML)​
    
    
    customModes:  
      - slug: docs-writer  
        name: 📝 Documentation Writer  
        description: Specialized for writing and editing technical documentation  
        roleDefinition: You are a technical writer specializing in clear documentation  
        groups:  
          - read  
          - - edit  
            - fileRegex: \.md$  
              description: Markdown files only  
        customInstructions: Focus on clear explanations and examples  
    

### Test Engineer with File Restrictions (YAML)​
    
    
    customModes:  
      - slug: test-engineer  
        name: 🧪 Test Engineer  
        description: Focused on writing and maintaining test suites  
        roleDefinition: You are a test engineer focused on code quality  
        whenToUse: Use for writing tests, debugging test failures, and improving test coverage  
        groups:  
          - read  
          - - edit  
            - fileRegex: \.(test|spec)\.(js|ts)$  
              description: Test files only  
          - command  
    

### Security Review Mode (YAML)​
    
    
    customModes:  
      - slug: security-review  
        name: 🔒 Security Reviewer  
        description: Read-only security analysis and vulnerability assessment  
        roleDefinition: You are a security specialist reviewing code for vulnerabilities  
        whenToUse: Use for security reviews and vulnerability assessments  
        customInstructions: |-  
          Focus on:  
          - Input validation issues  
          - Authentication and authorization flaws  
          - Data exposure risks  
          - Injection vulnerabilities  
        groups:  
          - read  
          - browser  
    

## Troubleshooting​

### Common Issues​

  * **Mode not appearing:** After creating or importing a mode, you may need to reload the VS Code window
  * **Invalid regex patterns:** Test your patterns using online regex testers before applying them
  * **Precedence confusion:** Remember that project modes completely override global modes with the same slug
  * **YAML syntax errors:** Use proper indentation (spaces, not tabs) and validate your YAML



### Tips for Working with YAML​

  * **Indentation is Key:** YAML uses indentation (spaces, not tabs) to define structure
  * **Colons for Key-Value Pairs:** Keys must be followed by a colon and a space (e.g., `slug: my-mode`)
  * **Hyphens for List Items:** List items start with a hyphen and a space (e.g., `- read`)
  * **Validate Your YAML:** Use online YAML validators or your editor's built-in validation



## Community Gallery​

Ready to explore more? Check out the [Show and Tell](https://github.com/Kilo-Org/kilocode/discussions/categories/show-and-tell) to discover and share custom modes created by the community!


---


## MCP Overview


# Model Context Protocol (MCP)

The Model Context Protocol (MCP) is a standard for extending Kilo Code's capabilities by connecting to external tools and services. MCP servers provide additional tools and resources that help Kilo Code accomplish tasks beyond its built-in capabilities, such as accessing databases, custom APIs, and specialized functionality.

## MCP Documentation​

This documentation is organized into several sections:

  * [**Using MCP in Kilo Code**](/docs/features/mcp/using-mcp-in-kilo-code) \- Comprehensive guide to configuring, enabling, and managing MCP servers with Kilo Code. Includes server settings, tool approval, and troubleshooting.

  * [**What is MCP?**](/docs/features/mcp/what-is-mcp) \- Clear explanation of the Model Context Protocol, its client-server architecture, and how it enables AI systems to interact with external tools.

  * [**STDIO & SSE Transports**](/docs/features/mcp/server-transports) \- Detailed comparison of local (STDIO) and remote (SSE) transport mechanisms with deployment considerations for each approach.

  * [**MCP vs API**](/docs/features/mcp/mcp-vs-api) \- Analysis of the fundamental distinction between MCP and REST APIs, explaining how they operate at different layers of abstraction for AI systems.


---


## Import, Export, and Reset Settings


# Import, Export, and Reset Settings

Kilo Code allows you to manage your configuration settings effectively through export, import, and reset options. These features are useful for backing up your setup, sharing configurations with others, or restoring default settings if needed.

You can find these options at the bottom of the Kilo Code settings page, accessible via the gear icon (__) in the Kilo Code chat view.

![Export, Import, and Reset buttons in Kilo Code settings](/docs/img/settings-management/settings-management.png)

_Image: Export, Import, and Reset buttons._

## Export Settings​

Clicking the **Export** button saves your current Kilo Code settings to a JSON file.

  * **What's Exported:** The file includes your configured API Provider Profiles and Global Settings (UI preferences, mode configurations, context settings, etc.).
  * **Security Warning:** The exported JSON file contains **all** your configured API Provider Profiles and Global Settings. Crucially, this includes **API keys in plaintext**. Treat this file as highly sensitive. Do not share it publicly or with untrusted individuals, as it grants access to your API accounts.
  * **Process:**
    1. Click **Export**.
    2. A file save dialog appears, suggesting `kilo-code-settings.json` as the filename (usually in your `~/Documents` folder).
    3. Choose a location and save the file.



This creates a backup of your configuration or a file you can share.

## Import Settings​

Clicking the **Import** button allows you to load settings from a previously exported JSON file.

  * **Process:**
    1. Click **Import**.
    2. A file open dialog appears. Select the `kilo-code-settings.json` file (or similarly named file) you want to import.
    3. Kilo Code reads the file, validates its contents against the expected schema, and applies the settings.
  * **Merging:** Importing settings **merges** the configurations. It adds new API profiles and updates existing ones and global settings based on the file content. It does **not** delete configurations present in your current setup but missing from the imported file.
  * **Validation:** Only valid settings matching the internal schema can be imported, preventing configuration errors. A success notification appears upon completion.



## Reset Settings​

Clicking the **Reset** button completely clears all Kilo Code configuration data and returns the extension to its default state. This is a destructive action intended for troubleshooting or starting fresh.

  * **Warning:** This action is **irreversible**. It permanently deletes all API configurations (including keys stored in secret storage), custom modes, global settings, and task history.

  * **Process:**

    1. Click the red **Reset** button.
    2. A confirmation dialog appears, warning that the action cannot be undone.
    3. Click "Yes" to confirm.
  * **What is Reset:**

    * **API Provider Profiles:** All configurations are deleted from settings and secret storage.
    * **Global Settings:** All preferences (UI, modes, approvals, browser, etc.) are reset to defaults.
    * **Custom Modes:** All user-defined modes are deleted.
    * **Secret Storage:** All API keys and other secrets managed by Kilo Code are cleared.
    * **Task History:** The current task stack is cleared.
  * **Result:** Kilo Code returns to its initial state, as if freshly installed, with default settings and no user configurations.




Use this option only if you are certain you want to remove all Kilo Code data or if instructed during troubleshooting. Consider exporting your settings first if you might want to restore them later.


---


## ask_followup_question


# ask_followup_question

The `ask_followup_question` tool enables interactive communication by asking specific questions to gather additional information needed to complete tasks effectively.

## Parameters​

The tool accepts these parameters:

  * `question` (required): The specific question to ask the user
  * `follow_up` (optional): A list of 2-4 suggested answers that help guide user responses, each within `<suggest>` tags



## What It Does​

This tool creates a conversational interface between Kilo Code and the user, allowing for gathering clarification, additional details, or user preferences when facing ambiguities or decision points. Each question can include suggested responses to streamline the interaction.

## When is it used?​

  * When critical information is missing from the original request
  * When Kilo Code needs to choose between multiple valid implementation approaches
  * When technical details or preferences are required to proceed
  * When Kilo Code encounters ambiguities that need resolution
  * When additional context would significantly improve the solution quality



## Key Features​

  * Provides a structured way to gather specific information without breaking workflow
  * Includes suggested answers to reduce user typing and guide responses
  * Maintains conversation history and context across interactions
  * Supports responses containing images and code snippets
  * Available in all modes as part of the "always available" tool set
  * Enables direct user guidance on implementation decisions
  * Formats responses with `<answer>` tags to distinguish them from regular conversation
  * Resets consecutive error counter when used successfully



## Limitations​

  * Limited to asking one specific question per tool use
  * Presents suggestions as selectable options in the UI
  * Cannot force structured responses – users can still respond freely
  * Excessive use can slow down task completion and create a fragmented experience
  * Suggested answers must be complete, with no placeholders requiring user edits
  * No built-in validation for user responses
  * Contains no mechanism to enforce specific answer formats



## How It Works​

When the `ask_followup_question` tool is invoked, it follows this process:

  1. **Parameter Validation** : Validates the required `question` parameter and checks for optional suggestions

     * Ensures question text is provided
     * Parses any suggested answers from the `follow_up` parameter using the `fast-xml-parser` library
     * Normalizes suggestions into an array format even if there's only one suggestion
  2. **JSON Transformation** : Converts the XML structure into a standardized JSON format for UI display
         
         {  
           question: "User's question here",  
           suggest: [  
             { answer: "Suggestion 1" },  
             { answer: "Suggestion 2" }  
           ]  
         }  
         

  3. **UI Integration** :

     * Passes the JSON structure to the UI layer via the `ask("followup", ...)` method
     * Displays selectable suggestion buttons to the user in the interface
     * Creates an interactive experience for selecting or typing a response
  4. **Response Collection and Processing** :

     * Captures user text input and any images included in the response
     * Wraps user responses in `<answer>` tags when returning to the assistant
     * Preserves any images included in the user's response
     * Maintains the conversational context by adding the response to the history
     * Resets the consecutive error counter when the tool is used successfully
  5. **Error Handling** :

     * Tracks consecutive mistakes using a counter
     * Resets the counter when the tool is used successfully
     * Provides specific error messages:
       * For missing parameters: "Missing required parameter 'question'"
       * For XML parsing: "Failed to parse operations: [error message]"
       * For invalid format: "Invalid operations xml format"
     * Contains safeguards to prevent tool execution when required parameters are missing
     * Increments consecutive mistake count when errors occur



## Workflow Sequence​

The question-answer cycle follows this sequence:

  1. **Information Gap Recognition** : Kilo Code identifies missing information needed to proceed
  2. **Specific Question Creation** : Kilo Code formulates a clear, targeted question
  3. **Suggestion Development** : Kilo Code creates relevant suggested answers (optional but recommended)
  4. **Tool Invocation** : Assistant invokes the tool with question and optional suggestions
  5. **UI Presentation** : Question and suggestions are displayed to the user as interactive elements
  6. **User Response** : The user selects a suggestion or provides a custom answer
  7. **Message Handling** : System handles both partial and complete messages
     * For streaming responses, processes chunks as they arrive
     * For complete messages, processes the entire response at once
     * Maintains state consistency regardless of message chunking
  8. **Response Processing** : System wraps the response in `<answer>` tags and preserves images
  9. **Context Integration** : Response is added to the conversation history
  10. **Task Continuation** : Kilo Code proceeds with the task using the new information



## Examples When Used​

  * When developing a web application, Kilo Code might ask about preferred styling frameworks (Bootstrap, Tailwind, custom CSS)
  * When creating an API, Kilo Code might ask about authentication methods (JWT, OAuth, API keys)
  * When refactoring code, Kilo Code might ask about prioritizing performance vs. readability
  * When setting up a database, Kilo Code might ask about specific schema design preferences
  * When creating a custom feature, Kilo Code might ask about specific behavior expectations
  * When troubleshooting errors, Kilo Code might ask about specific environment details



## Response Format​

When a user responds to a question, the response is formatted with `<answer>` tags for clarity and consistency. This format helps clearly separate the user's answer from other conversation elements.

Example response format:
    
    
    <answer>  
    Use Tailwind CSS for utility-first styling with maximum flexibility  
    </answer>  
    

Key characteristics of the response format:

  * Surrounded by `<answer>` tags
  * Preserves formatting of the original response
  * Maintains images if included in the response
  * Returns the complete text, even for long responses



## Usage Examples​

Asking about implementation preferences:
    
    
    <ask_followup_question>  
    <question>Which styling approach would you prefer for this web application?</question>  
    <follow_up>  
    <suggest>Use Bootstrap for rapid development with consistent components</suggest>  
    <suggest>Use Tailwind CSS for utility-first styling with maximum flexibility</suggest>  
    <suggest>Use vanilla CSS with custom styling for complete control and minimal dependencies</suggest>  
    </follow_up>  
    </ask_followup_question>  
    

Requesting technical clarification:
    
    
    <ask_followup_question>  
    <question>What database should this application use for storing user data?</question>  
    <follow_up>  
    <suggest>MongoDB for flexible schema and document-based storage</suggest>  
    <suggest>PostgreSQL for relational data with strong consistency guarantees</suggest>  
    <suggest>Firebase for real-time updates and simplified backend management</suggest>  
    <suggest>SQLite for lightweight local storage without external dependencies</suggest>  
    </follow_up>  
    </ask_followup_question>  
    

Addressing ambiguity in requirements:
    
    
    <ask_followup_question>  
    <question>How should the application handle user authentication?</question>  
    <follow_up>  
    <suggest>Implement email/password authentication with account verification</suggest>  
    <suggest>Use social login providers (Google, GitHub, etc.) for quick signup</suggest>  
    <suggest>Implement both email/password and social login options</suggest>  
    </follow_up>  
    </ask_followup_question>


---


## browser_action


# browser_action

The `browser_action` tool enables web automation and interaction via a Puppeteer-controlled browser. It allows Kilo Code to launch browsers, navigate to websites, click elements, type text, and scroll pages with visual feedback through screenshots.

## Parameters​

The tool accepts these parameters:

  * `action` (required): The action to perform:
    * `launch`: Start a new browser session at a URL
    * `click`: Click at specific x,y coordinates
    * `type`: Type text via the keyboard
    * `scroll_down`: Scroll down one page height
    * `scroll_up`: Scroll up one page height
    * `close`: End the browser session
  * `url` (optional): The URL to navigate to when using the `launch` action
  * `coordinate` (optional): The x,y coordinates for the `click` action (e.g., "450,300")
  * `text` (optional): The text to type when using the `type` action



## What It Does​

This tool creates an automated browser session that Kilo Code can control to navigate websites, interact with elements, and perform tasks that require browser automation. Each action provides a screenshot of the current state, enabling visual verification of the process.

## When is it used?​

  * When Kilo Code needs to interact with web applications or websites
  * When testing user interfaces or web functionality
  * When capturing screenshots of web pages
  * When demonstrating web workflows visually



## Key Features​

  * Provides visual feedback with screenshots after each action and captures console logs
  * Supports complete workflows from launching to page interaction to closing
  * Enables precise interactions via coordinates, keyboard input, and scrolling
  * Maintains consistent browser sessions with intelligent page loading detection
  * Operates in two modes: local (isolated Puppeteer instance) or remote (connects to existing Chrome)
  * Handles errors gracefully with automatic session cleanup and detailed messages
  * Optimizes visual output with support for various formats and quality settings
  * Tracks interaction state with position indicators and action history



## Browser Modes​

The tool operates in two distinct modes:

### Local Browser Mode (Default)​

  * Downloads and manages a local Chromium instance through Puppeteer
  * Creates a fresh browser environment with each launch
  * No access to existing user profiles, cookies, or extensions
  * Consistent, predictable behavior in a sandboxed environment
  * Completely closes the browser when the session ends



### Remote Browser Mode​

  * Connects to an existing Chrome/Chromium instance running with remote debugging enabled
  * Can access existing browser state, cookies, and potentially extensions
  * Faster startup as it reuses an existing browser process
  * Supports connecting to browsers in Docker containers or on remote machines
  * Only disconnects (doesn't close) from the browser when session ends
  * Requires Chrome to be running with remote debugging port open (typically port 9222)



## Limitations​

  * While the browser is active, only `browser_action` tool can be used
  * Browser coordinates are viewport-relative, not page-relative
  * Click actions must target visible elements within the viewport
  * Browser sessions must be explicitly closed before using other tools
  * Browser window has configurable dimensions (default 900x600)
  * Cannot directly interact with browser DevTools
  * Browser sessions are temporary and not persistent across Kilo Code restarts
  * Works only with Chrome/Chromium browsers, not Firefox or Safari
  * Local mode has no access to existing cookies; remote mode requires Chrome with debugging enabled



## How It Works​

When the `browser_action` tool is invoked, it follows this process:

  1. **Action Validation and Browser Management** :

     * Validates the required parameters for the requested action
     * For `launch`: Initializes a browser session (either local Puppeteer instance or remote Chrome)
     * For interaction actions: Uses the existing browser session
     * For `close`: Terminates or disconnects from the browser appropriately
  2. **Page Interaction and Stability** :

     * Ensures pages are fully loaded using DOM stability detection via `waitTillHTMLStable` algorithm
     * Executes requested actions (navigation, clicking, typing, scrolling) with proper timing
     * Monitors network activity after clicks and waits for navigation when necessary
  3. **Visual Feedback** :

     * Captures optimized screenshots using WebP format (with PNG fallback)
     * Records browser console logs for debugging purposes
     * Tracks mouse position and maintains paginated history of actions
  4. **Session Management** :

     * Maintains browser state across multiple actions
     * Handles errors and automatically cleans up resources
     * Enforces proper workflow sequence (launch → interactions → close)



## Workflow Sequence​

Browser interactions must follow this specific sequence:

  1. **Session Initialization** : All browser workflows must start with a `launch` action
  2. **Interaction Phase** : Multiple `click`, `type`, and scroll actions can be performed
  3. **Session Termination** : All browser workflows must end with a `close` action
  4. **Tool Switching** : After closing the browser, other tools can be used



## Examples When Used​

  * When creating a web form submission process, Kilo Code launches a browser, navigates to the form, fills out fields with the `type` action, and clicks submit.
  * When testing a responsive website, Kilo Code navigates to the site and uses scroll actions to examine different sections.
  * When capturing screenshots of a web application, Kilo Code navigates through different pages and takes screenshots at each step.
  * When demonstrating an e-commerce checkout flow, Kilo Code simulates the entire process from product selection to payment confirmation.



## Usage Examples​

Launching a browser and navigating to a website:
    
    
    <browser_action>  
    <action>launch</action>  
    <url>https://example.com</url>  
    </browser_action>  
    

Clicking at specific coordinates (e.g., a button):
    
    
    <browser_action>  
    <action>click</action>  
    <coordinate>450,300</coordinate>  
    </browser_action>  
    

Typing text into a focused input field:
    
    
    <browser_action>  
    <action>type</action>  
    <text>Hello, World!</text>  
    </browser_action>  
    

Scrolling down to see more content:
    
    
    <browser_action>  
    <action>scroll_down</action>  
    </browser_action>  
    

Closing the browser session:
    
    
    <browser_action>  
    <action>close</action>  
    </browser_action>


---


## execute_command


# execute_command

The `execute_command` tool runs CLI commands on the user's system. It allows Kilo Code to perform system operations, install dependencies, build projects, start servers, and execute other terminal-based tasks needed to accomplish user objectives.

## Parameters​

The tool accepts these parameters:

  * `command` (required): The CLI command to execute. Must be valid for the user's operating system.
  * `cwd` (optional): The working directory to execute the command in. If not provided, the current working directory is used.



## What It Does​

This tool executes terminal commands directly on the user's system, enabling a wide range of operations from file manipulations to running development servers. Commands run in managed terminal instances with real-time output capture, integrated with VS Code's terminal system for optimal performance and security.

## When is it used?​

  * When installing project dependencies (npm install, pip install, etc.)
  * When building or compiling code (make, npm run build, etc.)
  * When starting development servers or running applications
  * When initializing new projects (git init, npm init, etc.)
  * When performing file operations beyond what other tools provide
  * When running tests or linting operations
  * When needing to execute specialized commands for specific technologies



## Key Features​

  * Integrates with VS Code shell API for reliable terminal execution
  * Reuses terminal instances when possible through a registry system
  * Captures command output line by line with real-time feedback
  * Supports long-running commands that continue in the background
  * Allows specification of custom working directories
  * Maintains terminal history and state across command executions
  * Handles complex command chains appropriate for the user's shell
  * Provides detailed command completion status and exit code interpretation
  * Supports interactive terminal applications with user feedback loop
  * Shows terminals during execution for transparency
  * Validates commands for security using shell-quote parsing
  * Blocks potentially dangerous subshell execution patterns
  * Integrates with KiloCodeIgnore system for file access control
  * Handles terminal escape sequences for clean output



## Limitations​

  * Command access may be restricted by KiloCodeIgnore rules and security validations
  * Commands with elevated permission requirements may need user configuration
  * Behavior may vary across operating systems for certain commands
  * Very long-running commands may require specific handling
  * File paths should be properly escaped according to the OS shell rules
  * Not all terminal features may work with remote development scenarios



## How It Works​

When the `execute_command` tool is invoked, it follows this process:

  1. **Command Validation and Security Checks** :

     * Parses the command using shell-quote to identify components
     * Validates against security restrictions (subshell usage, restricted files)
     * Checks against KiloCodeIgnore rules for file access permissions
     * Ensures the command meets system security requirements
  2. **Terminal Management** :

     * Gets or creates a terminal through TerminalRegistry
     * Sets up the working directory context
     * Prepares event listeners for output capture
     * Shows the terminal for user visibility
  3. **Command Execution and Monitoring** :

     * Executes via VS Code's shellIntegration API
     * Captures output with escape sequence processing
     * Throttles output handling (100ms intervals)
     * Monitors for command completion or errors
     * Detects "hot" processes like compilers for special handling
  4. **Result Processing** :

     * Strips ANSI/VS Code escape sequences for clean output
     * Interprets exit codes with detailed signal information
     * Updates working directory tracking if changed by command
     * Provides command status with appropriate context



## Terminal Implementation Details​

The tool uses a sophisticated terminal management system:

  1. **First Priority: Terminal Reuse**

     * The TerminalRegistry tries to reuse existing terminals when possible
     * This reduces proliferation of terminal instances and improves performance
     * Terminal state (working directory, history) is preserved across commands
  2. **Second Priority: Security Validation**

     * Commands are parsed using shell-quote for component analysis
     * Dangerous patterns like `$(...)` and backticks are blocked
     * Commands are checked against KiloCodeIgnore rules for file access control
     * A prefix-based allowlist system validates command patterns
  3. **Performance Optimizations**

     * Output is processed in 100ms throttled intervals to prevent UI overload
     * Zero-copy buffer management uses index-based tracking for efficiency
     * Special handling for compilation and "hot" processes
     * Platform-specific optimizations for Windows PowerShell
  4. **Error and Signal Handling**

     * Exit codes are mapped to detailed signal information (SIGTERM, SIGKILL, etc.)
     * Core dump detection for critical failures
     * Working directory changes are tracked and handled automatically
     * Clean recovery from terminal disconnection scenarios



## Examples When Used​

  * When setting up a new project, Kilo Code runs initialization commands like `npm init -y` followed by installing dependencies.
  * When building a web application, Kilo Code executes build commands like `npm run build` to compile assets.
  * When deploying code, Kilo Code runs git commands to commit and push changes to a repository.
  * When troubleshooting, Kilo Code executes diagnostic commands to gather system information.
  * When starting a development server, Kilo Code launches the appropriate server command (e.g., `npm start`).
  * When running tests, Kilo Code executes the test runner command for the project's testing framework.



## Usage Examples​

Running a simple command in the current directory:
    
    
    <execute_command>  
    <command>npm run dev</command>  
    </execute_command>  
    

Installing dependencies for a project:
    
    
    <execute_command>  
    <command>npm install express mongodb mongoose dotenv</command>  
    </execute_command>  
    

Running multiple commands in sequence:
    
    
    <execute_command>  
    <command>mkdir -p src/components && touch src/components/App.js</command>  
    </execute_command>  
    

Executing a command in a specific directory:
    
    
    <execute_command>  
    <command>git status</command>  
    <cwd>./my-project</cwd>  
    </execute_command>  
    

Building and then starting a project:
    
    
    <execute_command>  
    <command>npm run build && npm start</command>  
    </execute_command>


---


## read_file


# read_file

The `read_file` tool examines the contents of files in a project. It allows Kilo Code to understand code, configuration files, and documentation to provide better assistance.

## Parameters​

The tool accepts these parameters:

  * `path` (required): The path of the file to read relative to the current working directory
  * `start_line` (optional): The starting line number to read from (1-based indexing)
  * `end_line` (optional): The ending line number to read to (1-based, inclusive)
  * `auto_truncate` (optional): Whether to automatically truncate large files when line range isn't specified (true/false)



## What It Does​

This tool reads the content of a specified file and returns it with line numbers for easy reference. It can read entire files or specific sections, and even extract text from PDFs and Word documents.

## When is it used?​

  * When Kilo Code needs to understand existing code structure
  * When Kilo Code needs to analyze configuration files
  * When Kilo Code needs to extract information from text files
  * When Kilo Code needs to see code before suggesting changes
  * When specific line numbers need to be referenced in discussions



## Key Features​

  * Displays file content with line numbers for easy reference
  * Can read specific portions of files by specifying line ranges
  * Extracts readable text from PDF and DOCX files
  * Intelligently truncates large files to focus on the most relevant sections
  * Provides method summaries with line ranges for large code files
  * Efficiently streams only requested line ranges for better performance
  * Makes it easy to discuss specific parts of code with line numbering



## Limitations​

  * May not handle extremely large files efficiently without using line range parameters
  * For binary files (except PDF and DOCX), may return content that isn't human-readable



## How It Works​

When the `read_file` tool is invoked, it follows this process:

  1. **Parameter Validation** : Validates the required `path` parameter and optional parameters
  2. **Path Resolution** : Resolves the relative path to an absolute path
  3. **Reading Strategy Selection** :
     * The tool uses a strict priority hierarchy (explained in detail below)
     * It chooses between range reading, auto-truncation, or full file reading
  4. **Content Processing** :
     * Adds line numbers to the content (e.g., "1 | const x = 13") where `1 |` is the line number.
     * For truncated files, adds truncation notice and method definitions
     * For special formats (PDF, DOCX, IPYNB), extracts readable text



## Reading Strategy Priority​

The tool uses a clear decision hierarchy to determine how to read a file:

  1. **First Priority: Explicit Line Range**

     * If either `start_line` or `end_line` is provided, the tool always performs a range read
     * The implementation efficiently streams only the requested lines, making it suitable for processing large files
     * This takes precedence over all other options
  2. **Second Priority: Auto-Truncation for Large Files**

     * This only applies when ALL of these conditions are met:
       * Neither `start_line` nor `end_line` is specified
       * The `auto_truncate` parameter is set to `true`
       * The file is not a binary file
       * The file exceeds the configured line threshold (typically 500-1000 lines)
     * When auto-truncation activates, the tool:
       * Reads only the first portion of the file (determined by the maxReadFileLine setting)
       * Adds a truncation notice showing the number of lines displayed vs. total
       * Provides a summary of method definitions with their line ranges
  3. **Default Behavior: Read Entire File**

     * If neither of the above conditions are met, it reads the entire file content
     * For special formats like PDF, DOCX, and IPYNB, it uses specialized extractors



## Examples When Used​

  * When asked to explain or improve code, Kilo Code first reads the relevant files to understand the current implementation.
  * When troubleshooting configuration issues, Kilo Code reads config files to identify potential problems.
  * When working with documentation, Kilo Code reads existing docs to understand the current content before suggesting improvements.



## Usage Examples​

Here are several scenarios demonstrating how the `read_file` tool is used and the typical output you might receive.

### Reading an Entire File​

To read the complete content of a file:

**Input:**
    
    
    <read_file>  
    <path>src/app.js</path>  
    </read_file>  
    

**Simulated Output (for a small file like`example_small.txt`):**
    
    
    1 | This is the first line.  
    2 | This is the second line.  
    3 | This is the third line.  
    

_(Output will vary based on the actual file content)_

### Reading Specific Lines​

To read only a specific range of lines (e.g., 46-68):

**Input:**
    
    
    <read_file>  
    <path>src/app.js</path>  
    <start_line>46</start_line>  
    <end_line>68</end_line>  
    </read_file>  
    

**Simulated Output (for lines 2-3 of`example_five_lines.txt`):**
    
    
    2 | Content of line two.  
    3 | Content of line three.  
    

_(Output shows only the requested lines with their original line numbers)_

### Reading a Large File (Auto-Truncation)​

When reading a large file without specifying lines and `auto_truncate` is enabled (or defaults to true based on settings):

**Input:**
    
    
    <read_file>  
    <path>src/large-module.js</path>  
    <auto_truncate>true</auto_truncate> <!-- Optional if default is true -->  
    </read_file>  
    

**Simulated Output (for`large_file.log` with 1500 lines, limit 1000):**
    
    
    1 | Log entry 1...  
    2 | Log entry 2...  
    ...  
    1000 | Log entry 1000...  
    [... truncated 500 lines ...]  
    

_(Output is limited to the configured maximum lines, with a truncation notice)_

### Attempting to Read a Non-Existent File​

If the specified file does not exist:

**Input:**
    
    
    <read_file>  
    <path>non_existent_file.txt</path>  
    </read_file>  
    

**Simulated Output (Error):**
    
    
    Error: File not found at path 'non_existent_file.txt'.  
    

### Attempting to Read a Blocked File​

If the file is excluded by rules in a `.kilocodeignore` file:

**Input:**
    
    
    <read_file>  
    <path>.env</path>  
    </read_file>  
    

**Simulated Output (Error):**
    
    
    Error: Access denied to file '.env' due to .kilocodeignore rules.


---


## search_files


# search_files

The `search_files` tool performs regex searches across multiple files in your project. It helps Kilo Code locate specific code patterns, text, or other content throughout your codebase with contextual results.

## Parameters​

The tool accepts these parameters:

  * `path` (required): The path of the directory to search in, relative to the current working directory
  * `regex` (required): The regular expression pattern to search for (uses Rust regex syntax)
  * `file_pattern` (optional): Glob pattern to filter files (e.g., '*.ts' for TypeScript files)



## What It Does​

This tool searches across files in a specified directory using regular expressions, showing each match with surrounding context. It's like having a powerful "Find in Files" feature that works across the entire project structure.

## When is it used?​

  * When Kilo Code needs to find where specific functions or variables are used
  * When Kilo Code helps with refactoring and needs to understand usage patterns
  * When Kilo Code needs to locate all instances of a particular code pattern
  * When Kilo Code searches for text across multiple files with filtering capabilities



## Key Features​

  * Searches across multiple files in a single operation using high-performance Ripgrep
  * Shows context around each match (1 line before and after)
  * Filters files by type using glob patterns (e.g., only TypeScript files)
  * Provides line numbers for easy reference
  * Uses powerful regex patterns for precise searches
  * Automatically limits output to 300 results with notification
  * Truncates lines longer than 500 characters with "[truncated...]" marker
  * Intelligently combines nearby matches into single blocks for readability



## Limitations​

  * Works best with text-based files (not effective for binary files like images)
  * Performance may slow with extremely large codebases
  * Uses Rust regex syntax, which may differ slightly from other regex implementations
  * Cannot search within compressed files or archives
  * Default context size is fixed (1 line before and after)
  * May display varying context sizes when matches are close together due to result grouping



## How It Works​

When the `search_files` tool is invoked, it follows this process:

  1. **Parameter Validation** : Validates the required `path` and `regex` parameters
  2. **Path Resolution** : Resolves the relative path to an absolute path
  3. **Search Execution** :
     * Uses Ripgrep (rg) for high-performance text searching
     * Applies file pattern filtering if specified
     * Collects matches with surrounding context
  4. **Result Formatting** :
     * Formats results with file paths, line numbers, and context
     * Displays 1 line of context before and after each match
     * Structures output for easy readability
     * Limits results to a maximum of 300 matches with notification
     * Truncates lines longer than 500 characters
     * Merges nearby matches into contiguous blocks



## Search Results Format​

The search results include:

  * Relative file paths for each matching file (prefixed with #)
  * Context lines before and after each match (1 line by default)
  * Line numbers padded to 3 spaces followed by `|` and the line content
  * A separator line (----) after each match group



Example output format:
    
    
    # rel/path/to/app.ts  
     11 |   // Some processing logic here  
     12 |   // TODO: Implement error handling  
     13 |   return processedData;  
    ----  
      
    # Showing first 300 of 300+ results. Use a more specific search if necessary.  
    

When matches occur close to each other, they're merged into a single block rather than shown as separate results:
    
    
    # rel/path/to/auth.ts  
     13 | // Some code here  
     14 | // TODO: Add proper validation  
     15 | function validateUser(credentials) {  
     16 |   // TODO: Implement rate limiting  
     17 |   return checkDatabase(credentials);  
    ----  
    

## Examples When Used​

  * When asked to refactor a function, Kilo Code first searches for all places the function is used to ensure comprehensive changes.
  * When investigating bugs, Kilo Code searches for similar patterns to identify related issues across the codebase.
  * When addressing technical debt, Kilo Code locates all TODO comments across the project.
  * When analyzing dependencies, Kilo Code finds all imports of a particular module.



## Usage Examples​

Searching for TODO comments in all JavaScript files:
    
    
    <search_files>  
    <path>src</path>  
    <regex>TODO|FIXME</regex>  
    <file_pattern>*.js</file_pattern>  
    </search_files>  
    

Finding all usages of a specific function:
    
    
    <search_files>  
    <path>.</path>  
    <regex>function\s+calculateTotal</regex>  
    <file_pattern>*.{js,ts}</file_pattern>  
    </search_files>  
    

Searching for a specific import pattern across the entire project:
    
    
    <search_files>  
    <path>.</path>  
    <regex>import\s+.*\s+from\s+['"]@components/</regex>  
    </search_files>


---


## Tool Use Overview


# Tool Use Overview

Kilo Code implements a sophisticated tool system that allows AI models to interact with your development environment in a controlled and secure manner. This document explains how tools work, when they're called, and how they're managed.

## Core Concepts​

### Tool Groups​

Tools are organized into logical groups based on their functionality:

Category| Purpose| Tools| Common Use  
---|---|---|---  
**Read Group**|  File system reading and searching| [read_file](/docs/features/tools/read-file), [search_files](/docs/features/tools/search-files), [list_files](/docs/features/tools/list-files), [list_code_definition_names](/docs/features/tools/list-code-definition-names)| Code exploration and analysis  
**Edit Group**|  File system modifications| [apply_diff](/docs/features/tools/apply-diff), [write_to_file](/docs/features/tools/write-to-file)| Code changes and file manipulation  
**Browser Group**|  Web automation| [browser_action](/docs/features/tools/browser-action)| Web testing and interaction  
**Command Group**|  System command execution| [execute_command](/docs/features/tools/execute-command)| Running scripts, building projects  
**MCP Group**|  External tool integration| [use_mcp_tool](/docs/features/tools/use-mcp-tool), [access_mcp_resource](/docs/features/tools/access-mcp-resource)| Specialized functionality through external servers  
**Workflow Group**|  Mode and task management| [switch_mode](/docs/features/tools/switch-mode), [new_task](/docs/features/tools/new-task), [ask_followup_question](/docs/features/tools/ask-followup-question), [attempt_completion](/docs/features/tools/attempt-completion), [update_todo_list](/docs/features/tools/update-todo-list)| Context switching and task organization  
  
### Always Available Tools​

Certain tools are accessible regardless of the current mode:

  * [ask_followup_question](/docs/features/tools/ask-followup-question): Gather additional information from users
  * [attempt_completion](/docs/features/tools/attempt-completion): Signal task completion
  * [switch_mode](/docs/features/tools/switch-mode): Change operational modes
  * [new_task](/docs/features/tools/new-task): Create subtasks
  * [update_todo_list](/docs/features/tools/update-todo-list): Manage step-by-step task tracking



## Available Tools​

### Read Tools​

These tools help Kilo Code understand your code and project:

  * [read_file](/docs/features/tools/read-file) \- Examines the contents of files
  * [search_files](/docs/features/tools/search-files) \- Finds patterns across multiple files
  * [list_files](/docs/features/tools/list-files) \- Maps your project's file structure
  * [list_code_definition_names](/docs/features/tools/list-code-definition-names) \- Creates a structural map of your code



### Edit Tools​

These tools help Kilo Code make changes to your code:

  * [apply_diff](/docs/features/tools/apply-diff) \- Makes precise, surgical changes to your code
  * [write_to_file](/docs/features/tools/write-to-file) \- Creates new files or completely rewrites existing ones



### Browser Tools​

These tools help Kilo Code interact with web applications:

  * [browser_action](/docs/features/tools/browser-action) \- Automates browser interactions



### Command Tools​

These tools help Kilo Code execute commands:

  * [execute_command](/docs/features/tools/execute-command) \- Runs system commands and programs



### MCP Tools​

These tools help Kilo Code connect with external services:

  * [use_mcp_tool](/docs/features/tools/use-mcp-tool) \- Uses specialized external tools
  * [access_mcp_resource](/docs/features/tools/access-mcp-resource) \- Accesses external data sources



### Workflow Tools​

These tools help manage the conversation and task flow:

  * [ask_followup_question](/docs/features/tools/ask-followup-question) \- Gets additional information from you
  * [attempt_completion](/docs/features/tools/attempt-completion) \- Presents final results
  * [switch_mode](/docs/features/tools/switch-mode) \- Changes to a different mode for specialized tasks
  * [new_task](/docs/features/tools/new-task) \- Creates a new subtask
  * [update_todo_list](/docs/features/tools/update-todo-list) \- Tracks task progress with step-by-step checklists



## Tool Calling Mechanism​

### When Tools Are Called​

Tools are invoked under specific conditions:

  1. **Direct Task Requirements**

     * When specific actions are needed to complete a task as decided by the LLM
     * In response to user requests
     * During automated workflows
  2. **Mode-Based Availability**

     * Different modes enable different tool sets
     * Mode switches can trigger tool availability changes
     * Some tools are restricted to specific modes
  3. **Context-Dependent Calls**

     * Based on the current state of the workspace
     * In response to system events
     * During error handling and recovery



### Decision Process​

The system uses a multi-step process to determine tool availability:

  1. **Mode Validation**
         
         isToolAllowedForMode(  
             tool: string,  
             modeSlug: string,  
             customModes: ModeConfig[],  
             toolRequirements?: Record<string, boolean>,  
             toolParams?: Record<string, any>  
         )  
         

  2. **Requirement Checking**

     * System capability verification
     * Resource availability
     * Permission validation
  3. **Parameter Validation**

     * Required parameter presence
     * Parameter type checking
     * Value validation



## Technical Implementation​

### Tool Call Processing​

  1. **Initialization**

     * Tool name and parameters are validated
     * Mode compatibility is checked
     * Requirements are verified
  2. **Execution**
         
         const toolCall = {  
             type: "tool_call",  
             name: chunk.name,  
             arguments: chunk.input,  
             callId: chunk.callId  
         }  
         

  3. **Result Handling**

     * Success/failure determination
     * Result formatting
     * Error handling



### Security and Permissions​

  1. **Access Control**

     * File system restrictions
     * Command execution limitations
     * Network access controls
  2. **Validation Layers**

     * Tool-specific validation
     * Mode-based restrictions
     * System-level checks



## Mode Integration​

### Mode-Based Tool Access​

Tools are made available based on the current mode:

  * **Code Mode** : Full access to file system tools, code editing capabilities, command execution
  * **Ask Mode** : Limited to reading tools, information gathering capabilities, no file system modifications
  * **Architect Mode** : Design-focused tools, documentation capabilities, limited execution rights
  * **Custom Modes** : Can be configured with specific tool access for specialized workflows



### Mode Switching​

  1. **Process**

     * Current mode state preservation
     * Tool availability updates
     * Context switching
  2. **Impact on Tools**

     * Tool set changes
     * Permission adjustments
     * Context preservation



## Best Practices​

### Tool Usage Guidelines​

  1. **Efficiency**

     * Use the most specific tool for the task
     * Avoid redundant tool calls
     * Batch operations when possible
  2. **Security**

     * Validate inputs before tool calls
     * Use minimum required permissions
     * Follow security best practices
  3. **Error Handling**

     * Implement proper error checking
     * Provide meaningful error messages
     * Handle failures gracefully



### Common Patterns​

  1. **Information Gathering**
         
         [ask_followup_question](/features/tools/ask-followup-question) → [read_file](/features/tools/read-file) → [search_files](/features/tools/search-files)  
         

  2. **Code Modification**
         
         [read_file](/features/tools/read-file) → [apply_diff](/features/tools/apply-diff) → [attempt_completion](/features/tools/attempt-completion)  
         

  3. **Task Management**
         
         [new_task](/features/tools/new-task) → [switch_mode](/features/tools/switch-mode) → [execute_command](/features/tools/execute-command)  
         

  4. **Progress Tracking**
         
         [update_todo_list](/features/tools/update-todo-list) → [execute_command](/features/tools/execute-command) → [update_todo_list](/features/tools/update-todo-list)  
         




## Error Handling and Recovery​

### Error Types​

  1. **Tool-Specific Errors**

     * Parameter validation failures
     * Execution errors
     * Resource access issues
  2. **System Errors**

     * Permission denied
     * Resource unavailable
     * Network failures
  3. **Context Errors**

     * Invalid mode for tool
     * Missing requirements
     * State inconsistencies



### Recovery Strategies​

  1. **Automatic Recovery**

     * Retry mechanisms
     * Fallback options
     * State restoration
  2. **User Intervention**

     * Error notifications
     * Recovery suggestions
     * Manual intervention options


---


## write_to_file


# write_to_file

The `write_to_file` tool creates new files or completely replaces existing file content with an interactive approval process. It provides a diff view for reviewing changes before they're applied.

## Parameters​

The tool accepts these parameters:

  * `path` (required): The path of the file to write to, relative to the current working directory
  * `content` (required): The complete content to write to the file
  * `line_count` (required): The number of lines in the file, including empty lines



## What It Does​

This tool writes content to a specified file, either creating a new file if it doesn't exist or completely overwriting an existing file. All changes require explicit user approval through a diff view interface, where users can review and even edit the proposed changes before they're applied.

## When is it used?​

  * When Kilo Code needs to create a new file from scratch
  * When Kilo Code needs to completely rewrite an existing file
  * When creating multiple files for a new project
  * When generating configuration files, documentation, or source code
  * When you need to review changes before they're applied



## Key Features​

  * Interactive Approval: Shows changes in a diff view requiring explicit approval before applying
  * User Edit Support: Allows editing the proposed content before final approval
  * Safety Measures: Detects code omission, validates paths, and prevents truncated content
  * Editor Integration: Opens a diff view that scrolls to the first difference automatically
  * Content Preprocessing: Handles artifacts from different AI models to ensure clean content
  * Access Control: Validates against `.kilocodeignore` restrictions before making changes
  * Parent Directories: May handle directory creation through system dependencies
  * Complete Replacement: Provides a fully transformed file in a single operation



## Limitations​

  * Not suitable for existing files: Much slower and less efficient than `apply_diff` for modifying existing files
  * Performance with large files: Operation becomes significantly slower with larger files
  * Complete overwrite: Replaces entire file content, cannot preserve original content
  * Line count required: Needs accurate line count to detect potential content truncation
  * Review overhead: The approval process adds extra steps compared to direct edits
  * Interactive only: Cannot be used in automated workflows that require non-interactive execution



## How It Works​

When the `write_to_file` tool is invoked, it follows this process:

  1. **Parameter Validation** : Validates the required parameters and permissions

     * Checks that `path`, `content`, and `line_count` are provided
     * Validates the file is allowed (not restricted by `.kilocodeignore`)
     * Ensures the path is within the workspace boundaries
     * Tracks consecutive mistake counts for missing parameters
     * Shows specific error messages for each validation failure
  2. **Content Preprocessing** :

     * Removes code block markers that might be added by AI models
     * Handles escaped HTML entities (specifically for non-Claude models)
     * Strips line numbers if accidentally included in content
     * Performs model-specific processing for different AI providers
  3. **Diff View Generation** :

     * Opens a diff view in the editor showing the proposed changes
     * Adds a 300ms delay to ensure UI responsiveness
     * Scrolls automatically to the first difference
     * Highlights changes for easy review
  4. **User Approval Process** :

     * Waits for explicit user approval to proceed
     * Allows users to edit the content in the diff view
     * Captures any user edits for the final content
     * Provides option to reject changes entirely
     * Detects and incorporates user modifications into the final result
  5. **Safety Validation** :

     * Detects potential content truncation by comparing with provided line count
     * Shows warnings if content appears incomplete
     * Validates file path and access permissions
     * Specifically checks if files are outside the workspace with `isOutsideWorkspace` flag
  6. **File Writing** :

     * Writes the approved content (with any user edits) to the file
     * Provides confirmation of successful write
     * Resets the consecutive mistakes counter on success



## Examples When Used​

  * When creating a new project, Kilo Code generates multiple files but lets you review each before committing changes.
  * When setting up configuration files, Kilo Code shows the proposed configuration in a diff view for approval.
  * When generating documentation, Kilo Code creates markdown files but lets you make final adjustments in the diff view.
  * When developing a prototype, Kilo Code shows complete source files in a diff view where you can fine-tune before saving.



## Usage Examples​

Creating a new JSON configuration file:
    
    
    <write_to_file>  
    <path>config/settings.json</path>  
    <content>  
    {  
      "apiEndpoint": "https://api.example.com",  
      "theme": {  
        "primaryColor": "#007bff",  
        "secondaryColor": "#6c757d",  
        "fontFamily": "Arial, sans-serif"  
      },  
      "features": {  
        "darkMode": true,  
        "notifications": true,  
        "analytics": false  
      },  
      "version": "1.0.0"  
    }  
    </content>  
    <line_count>14</line_count>  
    </write_to_file>  
    

Creating a simple HTML file:
    
    
    <write_to_file>  
    <path>src/index.html</path>  
    <content>  
    <!DOCTYPE html>  
    <html lang="en">  
    <head>  
      <meta charset="UTF-8">  
      <meta name="viewport" content="width=device-width, initial-scale=1.0">  
      <title>My Application</title>  
      <link rel="stylesheet" href="styles.css">  
    </head>  
    <body>  
      <div id="app"></div>  
      <script src="app.js"></script>  
    </body>  
    </html>  
    </content>  
    <line_count>13</line_count>  
    </write_to_file>  
    

Creating a JavaScript module:
    
    
    <write_to_file>  
    <path>src/utils/helpers.js</path>  
    <content>  
    /**  
     * Utility functions for the application  
     */  
      
    export function formatDate(date) {  
      return new Date(date).toLocaleDateString();  
    }  
      
    export function calculateTotal(items) {  
      return items.reduce((sum, item) => sum + item.price, 0);  
    }  
      
    export function debounce(func, delay) {  
      let timeout;  
      return function(...args) {  
        clearTimeout(timeout);  
        timeout = setTimeout(() => func.apply(this, args), delay);  
      };  
    }  
    </content>  
    <line_count>18</line_count>  
    </write_to_file>


---


## Installing Kilo Code


# Installing Kilo Code

Kilo Code is a VS Code extension that brings AI-powered coding assistance directly to your editor. Install using one of these methods:

  * **VS Code Marketplace (Recommended)** \- fastest method for standard VS Code users
  * **Cursor Marketplace** \- recommended way for Cursor users
  * **Open VSX Registry** \- for VS Code-compatible editors like VSCodium or Windsurf
  * **Manually install the .vsix file** \- direct installation from the GitHub Release



## VS Code Marketplace​

tip

If you already have VS Code installed: [Click here to install Kilo Code](vscode:extension/kilocode.Kilo-Code)

alternatively, you can:

  1. Open VS Code
  2. Access Extensions: Click the Extensions icon in the Side Bar or press `Ctrl+Shift+X` (Windows/Linux) or `Cmd+Shift+X` (macOS)
  3. Search for "Kilo Code"
  4. Select "Kilo Code" by Kilo Code and click **Install**
  5. Reload VS Code if prompted



After installation, find the Kilo Code icon (![](/docs/img/kilo-v1.svg)) in the Side Bar to open the Kilo Code panel.

![VS Code marketplace with Kilo Code extension ready to install](/docs/img/installing/installing.png)

_VS Code marketplace with Kilo Code extension ready to install_

## Cursor Marketplace​

tip

If you already have Cursor installed: [Click here to install Kilo Code](cursor:extension/kilocode.Kilo-Code)

alternatively, you can:

  1. Open Cursor
  2. Access Extensions: Click the Extensions icon in the Side Bar or press `Ctrl+Shift+X` (Windows/Linux) or `Cmd+Shift+X` (macOS)
  3. Search for "Kilo Code"
  4. Select "Kilo Code" by Kilo Code and click **Install**
  5. Reload Cursor if prompted



After installation, find the Kilo Code icon (![](/docs/img/kilo-v1.svg)) in the Side Bar to open the Kilo Code panel.

## Open VSX Registry​

[Open VSX Registry](https://open-vsx.org/) is an open-source alternative to the VS Code Marketplace for VS Code-compatible editors that cannot access the official marketplace due to licensing restrictions.

For VS Code-compatible editors like VSCodium, Gitpod, Eclipse Theia, and Windsurf, you can browse and install directly from the [Kilo Code page on Open VSX Registry](https://open-vsx.org/extension/kilocode/Kilo-Code).

  1. Open your editor
  2. Access the Extensions view (Side Bar icon or `Ctrl+Shift+X` / `Cmd+Shift+X`)
  3. Your editor should be pre-configured to use Open VSX Registry
  4. Search for "Kilo Code"
  5. Select "Kilo Code" and click **Install**
  6. Reload the editor if prompted



note

If your editor isn't automatically configured for Open VSX Registry, you may need to set it as your extension marketplace in settings. Consult your specific editor's documentation for instructions.

## Manual Installation from VSIX​

If you prefer to download and install the VSIX file directly:

  1. **Download the VSIX file:**

     * Find official releases on the [Kilo Code GitHub Releases page](https://github.com/Kilo-Org/kilocode/releases)
     * Download the `.vsix` file from the [latest release](https://github.com/Kilo-Org/kilocode/releases/latest)
  2. **Install in VS Code:**

     * Open VS Code
     * Access Extensions view
     * Click the "..." menu in the Extensions view
     * Select "Install from VSIX..."
     * Browse to and select your downloaded `.vsix` file

![VS Code's Install from VSIX dialog](/docs/img/installing/installing-2.png)

_Installing Kilo Code using VS Code's "Install from VSIX" dialog_

## Troubleshooting​

**Extension Not Visible**

  * Restart VS Code
  * Verify Kilo Code is listed and enabled in Extensions
  * Try disabling and re-enabling the extension in Extensions
  * Check Output panel for errors (View → Output, select "Kilo Code")



**Installation Problems**

  * Ensure stable internet connection
  * Verify VS Code version 1.84.0 or later
  * If VS Code Marketplace is inaccessible, try the Open VSX Registry method



## Getting Support​

If you encounter issues not covered here:

  * Join our [Discord community](https://kilocode.ai/discord) for real-time support
  * Submit issues on [GitHub](https://github.com/Kilo-Org/kilocode/issues)
  * Visit our [Reddit community](https://www.reddit.com/r/KiloCode)


---


## Setting up Kilo Code


# Setting up Kilo Code

When you sign up for Kilo Code, you'll receive **free credits** to help you get started. To claim your credits:

  1. **Sign up:** Complete the registration process
  2. **First top-up:** Add funds to your account (min $5) and get $20 bonus credits
  3. **Start Coding:** Enjoy your $20 in free credits



About the temporary holds

Sometimes, we may required a temporary hold $0.50 hold is for identity verification only:

  * **Not a charge** \- This is a temporary authorization that will not be charged
  * **Instant release** \- Kilo Code releases the hold immediately after verification
  * **Bank processing** \- While we release instantly, it may take a few business days for funds to return (varies by bank)



## Registration process​

Kilo Code provides a simple registration process that gives you access to the latest frontier coding models with your Kilo Code login.

  1. Click on "Try Kilo Code for Free" in the extension
  2. Sign in with your Google account to kilocode.ai
  3. kilocode.ai will prompt you to open Visual Studio Code
     * When using an IDE in a web browser, you will be asked to copy the API key manually instead
  4. Once you allow it to Open VS Code, you must also allow VS Code to open the authorization URL

![Sign up and registration flow with Kilo Code](/docs/img/setting-up/signupflow.gif)

That's it - you're all set! Now you can start with [your first task](/docs/getting-started/your-first-task)

Need Help?

If you have any questions about pricing or tokens, please reach out to our [support team](mailto:hi@kilocode.ai) or ask in our [Discord community](https://kilocode.ai/discord).


---


## Starting Your First Task with Kilo Code


# Starting Your First Task with Kilo Code

This quick tour shows how Kilo Code handles a simple request from start to finish.

After you [set up Kilo Code](/docs/getting-started/setting-up), follow these steps:

## Step 1: Open the Kilo Code Panel​

Click the Kilo Code icon (![](/docs/img/kilo-v1.svg)) in the VS Code Primary Side Bar (vertical bar on the side of the window) to open the chat interface. If you don't see the icon, verify the extension is [installed](/docs/getting-started/installing) and enabled.

![Kilo Code icon in VS Code Primary Side Bar](/docs/img/your-first-task/your-first-task.png)

_The Kilo Code icon in the Primary Side Bar opens the chat interface._

## Step 2: Type Your Task​

Type a clear, concise description of what you want Kilo Code to do in the chat box at the bottom of the panel. Examples of effective tasks:

  * "Create a file named `hello.txt` containing 'Hello, world!'."
  * "Write a Python function that adds two numbers."
  * "Create an HTML file for a simple website with the title 'Kilo test'"



No special commands or syntax needed—just use plain English.

![Typing a task in the Kilo Code chat interface](/docs/img/your-first-task/your-first-task-6.png)

_Enter your task in natural language - no special syntax required._

## Step 3: Send Your Task​

Press Enter or click the Send icon (__) to the right of the input box.

## Step 4: Review and Approve Actions​

Kilo Code analyzes your request and proposes specific actions. These may include:

  * **Reading files:** Shows file contents it needs to access
  * **Writing to files:** Displays a diff with proposed changes (added lines in green, removed in red)
  * **Executing commands:** Shows the exact command to run in your terminal
  * **Using the Browser:** Outlines browser actions (click, type, etc.)
  * **Asking questions:** Requests clarification when needed to proceed

![Reviewing a proposed file creation action](/docs/img/your-first-task/your-first-task-7.png)

_Kilo Code shows exactly what action it wants to perform and waits for your approval._

  * In **Code** mode, writing capabilities are on by default.
  * In **Architect** and **Ask** modes, Kilo Code won't write code.



tip

The level of autonomy is configurable, allowing you to make the agent more or less autonomous.

You can learn more about [using modes](/docs/basic-usage/using-modes) and [auto-approving actions](/docs/features/auto-approving-actions).

## Step 5: Iterate​

Kilo Code works iteratively. After each action, it waits for your feedback before proposing the next step. Continue this review-approve cycle until your task is complete.

![Final result of a completed task showing the iteration process](/docs/img/your-first-task/your-first-task-8.png)

_After completing the task, Kilo Code shows the final result and awaits your next instruction._

## Conclusion​

You've completed your first task. Along the way you learned:

  * How to interact with Kilo Code using natural language
  * Why approval keeps you in control
  * How iteration lets the AI refine its work



Ready for more? Explore different [modes](/docs/basic-usage/using-modes) or try [auto-approval](/docs/features/auto-approving-actions) to speed up repetitive tasks.


---


## Kilo Code Documentation


# Kilo Code Documentation

Kilo Code **accelerates** development with AI-driven code generation and task automation. This open source extension plugs directly into VS Code.

## What Can Kilo Code Do?​

  * 🚀 **Generate Code** from natural language descriptions
  * 🔧 **Refactor & Debug** existing code
  * 📝 **Write & Update** documentation
  * 🤔 **Answer Questions** about your codebase
  * 🔄 **Automate** repetitive tasks
  * 🏗️ **Create** new files and projects



## Quick Start​

  1. [Install Kilo Code](/docs/getting-started/installing)
  2. [Set up Kilo Code](/docs/getting-started/setting-up)
  3. [Try Your First Task](/docs/getting-started/your-first-task)



## Features​

![GIF showing some of the capabilities of Kilo Code](/docs/img/kilogif.gif)

### Basics​

Use [the chat interface](/docs/basic-usage/the-chat-interface) to tell Kilo Code what you need. It relies on coding‑optimized AI models to complete each request.

  * Switch [modes](/docs/basic-usage/using-modes) to fit the task
  * Control allowed [actions](/docs/features/auto-approving-actions)
  * Run direct [code actions](/docs/features/code-actions)



### Using Kilo Code​

#### Multiple Modes​

Kilo Code adapts to your needs with specialized [modes](/docs/basic-usage/using-modes):

  * [**Code Mode:**](/docs/basic-usage/using-modes#code-mode-default) For general-purpose coding tasks
  * [**Architect Mode:**](/docs/basic-usage/using-modes#architect-mode) For planning and technical leadership
  * [**Ask Mode:**](/docs/basic-usage/using-modes#ask-mode) For answering questions and providing information
  * [**Debug Mode:**](/docs/basic-usage/using-modes#debug-mode) For systematic problem diagnosis
  * **[Custom Modes](/docs/features/custom-modes):** Create unlimited specialized personas for security auditing, performance optimization, documentation, or any other task



#### Core Tools​

Kilo Code comes with powerful [tools](/docs/features/tools/tool-use-overview) that can:

  * [Read](/docs/features/tools/read-file) and [write](/docs/features/tools/write-to-file) files in your project
  * [Execute commands](/docs/features/tools/execute-command) in your VS Code terminal
  * [Control a web browser](/docs/features/tools/browser-action)
  * [Ask follow-up questions](/docs/features/tools/ask-followup-question)
  * [Search your codebase](/docs/features/tools/search-files)



See the complete [Tools Reference](/docs/features/tools/tool-use-overview) for all available tools.

### Extending Kilo Code​

  * **[MCP (Model Context Protocol)](/docs/features/mcp/overview):** Add unlimited custom tools, integrate with external APIs, connect to databases, or create specialized development tools
  * **[Local Models](/docs/advanced-usage/local-models):** Run Kilo Code with local AI models for offline use or enhanced privacy



### Customizing Kilo Code​

Make Kilo Code work your way with:

  * [Settings Management](/docs/features/settings-management) for configuring your experience
  * [Custom Modes](/docs/features/custom-modes) for specialized tasks
  * [Custom Rules](/docs/advanced-usage/custom-rules) for project-specific rules
  * [Custom Instructions](/docs/advanced-usage/custom-instructions) for global plugin-wide instructions
  * [API Configuration Profiles](/docs/features/api-configuration-profiles) for different model providers
  * [Auto-Approval Settings](/docs/features/auto-approving-actions) for faster workflows



## Resources​

### Documentation​

  * [Using Kilo Code](/docs/basic-usage/the-chat-interface) \- Learn the basics
  * [Core Concepts](/docs/features/auto-approving-actions) \- Master key features
  * [Advanced Usage](/docs/advanced-usage/prompt-engineering) \- Take your skills further
  * [Frequently Asked Questions](/docs/faq) \- Get answers to common questions



### Community​

  * **Discord:** [Join our Discord server](https://kilocode.ai/discord) for real-time help and discussions
  * **Reddit:** [Visit our subreddit](https://www.reddit.com/r/kilocode/) to share experiences and tips
  * **YouTube:** [Check out our YouTube](https://www.youtube.com/@Kilo-Code) to learn hands on skills when using Kilo Code
  * **GitHub:** Report [issues](https://github.com/Kilo-Org/kilocode/issues) or request [features](https://github.com/Kilo-Org/kilocode/discussions/categories/ideas)



Ready to get started? Click the **Next** button below to begin your journey with Kilo Code!


---


## Get Started with Kilo for Teams in 10 Minutes


# Get Started with Kilo for Teams in 10 Minutes

Kilo for Teams brings transparent AI coding to your entire engineering organization. No markup on AI costs, no vendor lock-in, complete usage visibility.

**Launch Date:** September 10, 2025 | **Pricing:** $29/user/month

## What You Get​

  * **Zero markup** on AI provider costs - pay exactly what providers charge
  * **No rate limiting** or quality degradation during peak usage
  * **Centralized billing** \- one invoice for your whole team
  * **Complete transparency** \- see every request, cost, and usage pattern
  * **Team management** \- roles, permissions, and usage controls
  * **Early adopter bonus** \- $20 in free AI credits per seat



## Before You Begin​

  * Company email address (recommended for easier team management)
  * Approximate team size for initial seat planning
  * Credit card for billing setup
  * VS Code installed for team members



## Quick Setup Guide​

### Step 1: Create Your Organization​

  1. Visit [app.kilocode.com](https://app.kilocode.com)
  2. Sign up using your company email
  3. Click **Organizations** in the left sidebar and then **Create New Organization**

![Create new organization button](/docs/img/teams/create-team.png)

### Step 2: Subscribe to Teams​

  1. Enter your organization name
  2. Select your initial seat count
  3. Complete checkout process

![Create your organization and subscribe](/docs/img/teams/subscribe.png)

💡 **Early Adopter Bonus:** Receive $20 in free AI credits per seat when you sign up before October 31, 2025.

### Step 3: Invite Your Team​

  1. Go to your **Organization**
  2. Click **Invite Member**
  3. Enter team member email
  4. Assign roles:
     * **Owner** \- Full administrative access
     * **Admin** \- Team management without billing
     * **Member** \- Standard usage access

![Invite your team members](/docs/img/teams/invite-member.png)

### Step 4: Team Members Install Extension​

Team members receive invitation emails with these steps:

  1. Accept the team invitation
  2. Install Kilo Code from [VS Code Marketplace](vscode:extension/kilocode.kilo-code)
  3. Sign in with their invited email
  4. Start coding with AI assistance



## What Happens Next​

  * **Immediate access** to all supported AI models
  * **Real-time usage tracking** in your dashboard
  * **Transparent billing** \- see exactly what each request costs
  * **Team analytics** \- understand usage patterns and optimization opportunities

![Team usage details page](/docs/img/teams/usage-details.png)

## First Steps for Your Team​

  1. **Try basic tasks** \- code generation, debugging, documentation
  2. **Explore different modes** \- Code, Architect, Ask, Debug
  3. **Set personal preferences** \- model selection, auto-approval settings
  4. **Review usage patterns** in the dashboard after first week



## Getting Support​

You can find the dedicated Teams support methods directly on your Organaization's page.

## Next Steps​

  * [Learn about team roles and permissions](/docs/teams/roles-permissions)
  * [Explore the dashboard features](/docs/teams/dashboard)
  * [Set up team management policies](/docs/teams/team-management)


---


## Kilo Code 文档


# Kilo Code 文档

Kilo Code 通过 AI 驱动的代码生成和任务自动化**加速** 开发。这个开源扩展直接集成到 VS Code 中。

## Kilo Code 能做什么？​

  * 🚀 **生成代码** ：根据自然语言描述生成代码
  * 🔧 **重构与调试** ：优化现有代码并修复问题
  * 📝 **编写与更新** ：创建和更新文档
  * 🤔 **回答问题** ：解答关于代码库的疑问
  * 🔄 **自动化** ：自动化重复性任务
  * 🏗️ **创建** ：新建文件和项目



## 快速开始​

  1. [安装 Kilo Code](/docs/zh-CN/getting-started/installing)
  2. [设置 Kilo Code](/docs/zh-CN/getting-started/setting-up)
  3. [尝试你的首个任务](/docs/zh-CN/getting-started/your-first-task)



## 功能​

![展示 Kilo Code 部分功能的 GIF](/docs/img/kilogif.gif)

### 基础功能​

使用[聊天界面](/docs/zh-CN/basic-usage/the-chat-interface)告诉 Kilo Code 您需要什么。它依赖于针对编码优化的 AI 模型来完成每个请求。

  * 切换[模式](/docs/zh-CN/basic-usage/using-modes)以适应任务
  * 控制允许的[操作](/docs/zh-CN/features/auto-approving-actions)
  * 运行直接[代码操作](/docs/zh-CN/features/code-actions)



### 使用 Kilo Code​

#### 多种模式​

Kilo Code 通过专门的[模式](/docs/zh-CN/basic-usage/using-modes)适应你的需求：

  * [**Code 模式：**](/docs/zh-CN/basic-usage/using-modes#code-mode-default) 用于通用编码任务
  * [**Architect 模式：**](/docs/zh-CN/basic-usage/using-modes#architect-mode) 用于规划和技术领导
  * [**Ask 模式：**](/docs/zh-CN/basic-usage/using-modes#ask-mode) 用于回答问题并提供信息
  * [**Debug 模式：**](/docs/zh-CN/basic-usage/using-modes#debug-mode) 用于系统化问题诊断
  * **[自定义模式](/docs/zh-CN/features/custom-modes)：** 创建无限数量的专门角色，用于安全审计、性能优化、文档编写或任何其他任务



#### 核心工具​

Kilo Code 配备了强大的[工具](/docs/zh-CN/features/tools/tool-use-overview)，可以：

  * [读取](/docs/zh-CN/features/tools/read-file)和[写入](/docs/zh-CN/features/tools/write-to-file)项目中的文件
  * 在你的 VS Code 终端中[执行命令](/docs/zh-CN/features/tools/execute-command)
  * [控制网页浏览器](/docs/zh-CN/features/tools/browser-action)
  * [提问跟进问题](/docs/zh-CN/features/tools/ask-followup-question)
  * [搜索你的代码库](/docs/zh-CN/features/tools/search-files)



查看完整的[工具参考](/docs/zh-CN/features/tools/tool-use-overview)以了解所有可用工具。

### 扩展 Kilo Code​

  * **[MCP（模型上下文协议）](/docs/zh-CN/features/mcp/overview)：** 添加无限自定义工具，集成外部 API，连接数据库，或创建专门的开发工具
  * **[本地模型](/docs/zh-CN/advanced-usage/local-models)：** 使用本地 AI 模型运行 Kilo Code，以实现离线使用或增强隐私



### 自定义 Kilo Code​

通过以下方式让 Kilo Code 按照你的方式工作：

  * [设置管理](/docs/zh-CN/features/settings-management)来配置你的体验
  * [自定义模式](/docs/zh-CN/features/custom-modes)用于专门任务
  * [自定义规则](/docs/zh-CN/advanced-usage/custom-rules)用于项目特定规则
  * [自定义指令](/docs/zh-CN/advanced-usage/custom-instructions)用于全局插件范围内的指令
  * [API 配置配置文件](/docs/zh-CN/features/api-configuration-profiles)用于不同的模型提供商
  * [自动批准设置](/docs/zh-CN/features/auto-approving-actions)用于更快的工作流程



## 资源​

### 文档​

  * [使用 Kilo Code](/docs/zh-CN/basic-usage/the-chat-interface) \- 学习基础知识
  * [核心概念](/docs/zh-CN/features/auto-approving-actions) \- 掌握关键功能
  * [高级用法](/docs/zh-CN/advanced-usage/prompt-engineering) \- 进一步提升你的技能
  * [常见问题解答](/docs/zh-CN/faq) \- 获取常见问题的答案



### 社区​

  * **Discord：** [加入我们的 Discord 服务器](https://kilocode.ai/discord)以获取实时帮助和讨论
  * **Reddit：** [访问我们的 subreddit](https://www.reddit.com/r/kilocode/)以分享经验和技巧
  * **YouTube：** [查看我们的 YouTube](https://www.youtube.com/@Kilo-Code)以学习使用 Kilo Code 的实践技能
  * **GitHub：** 在[问题页面](https://github.com/Kilo-Org/kilocode/issues)报告问题或在[功能请求页面](https://github.com/Kilo-Org/kilocode/discussions/categories/ideas)提出建议



准备好开始了吗？点击下方的**下一步** 按钮，开启你的 Kilo Code 之旅！


---

