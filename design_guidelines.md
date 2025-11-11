# Design Guidelines: ChatGPT-Inspired AI Chat Application

## Design Approach
**Reference-Based Approach**: Directly inspired by OpenAI's ChatGPT interface - minimal, conversation-focused design with excellent readability and clean interaction patterns.

## Color Palette
- **Primary Green**: #10A37F (ChatGPT brand green - for accents, buttons, links)
- **Background**: #FFFFFF (pure white)
- **Secondary Background**: #F7F7F8 (light grey for subtle contrast)
- **User Messages**: #D1ECF1 (light blue bubbles)
- **AI Messages**: #F1F1F1 (light grey bubbles)
- **Text**: #202123 (dark, high contrast)
- **Borders**: #E5E5E5 (subtle light borders)

## Typography
- **Font Families**: SF Pro Display (primary), Inter (fallback)
- **Hierarchy**:
  - Message text: 16px regular
  - Input field: 16px regular
  - Timestamps: 12px regular, reduced opacity
  - System messages: 14px regular

## Layout System
- **Spacing Units**: Tailwind units of 2, 4, 6, 8, and 12 for consistent rhythm
- **Chat Container**: Centered with max-width (max-w-3xl), full viewport height
- **Message Spacing**: 16px (p-4) between messages, 12px (p-3) internal padding

## Component Library

### Chat Interface
- **Message Bubbles**: 12px border radius, 16px padding, max-width to prevent overly wide messages
- **User Messages**: Right-aligned, light blue background (#D1ECF1)
- **AI Messages**: Left-aligned, light grey background (#F1F1F1), include AI avatar/icon
- **Scrollable Area**: Auto-scroll to bottom on new messages, smooth scrolling behavior

### Input Field
- **Container**: Fixed to bottom, white background, subtle top border
- **Text Input**: Clean, rounded corners (8px radius), generous padding (12px), border on focus
- **Send Button**: ChatGPT green (#10A37F), rounded, hover state with slight darkening
- **Enter Key**: Submit on Enter, Shift+Enter for new line

### Loading State
- **Typing Indicator**: Animated dots in AI message bubble position while generating response

### Navigation/Header
- **Minimal Top Bar**: ChatGPT logo/branding, optional new chat button
- **Clean, Non-Intrusive**: White background, subtle border bottom

## Responsive Design
- **Mobile-First**: Stack messages vertically, maintain readability
- **Desktop**: Centered container with breathing room on sides
- **Breakpoints**: md: for tablet adjustments, lg: for desktop refinements

## Interaction Patterns
- **Message Entry**: Instant feedback, smooth transitions
- **Auto-Focus**: Input field always ready for typing
- **Scroll Behavior**: Automatic scroll to latest message
- **Loading State**: Clear visual feedback while AI responds

## Images
No hero images or decorative imagery. This is a pure conversational interface focused entirely on the chat experience - clean, minimal, and distraction-free like ChatGPT.