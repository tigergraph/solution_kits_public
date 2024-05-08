# Tools For Generating CoPilot Questions

This page has suggestions for generating CoPilot questions for each
of our Solution Kits.  The process is as follows:

1. Generate a list of Personnas for each Solution Kit.
Exclude specific personas like a performance tuning engineer or a security auditor.
2. For each Persona, generate a list of the questions that persona would
ask. Make sure the questions include specific parameters passed to functions.
3. Review the questions for usefulness
4. Check to see what questions are implemented by our solution kits.
5. Help the Solution Kit authors prioritize new GSQL functions or documents that
are part of the solution kits.

## Generate a List of Personas

To start, create a detailed description of the application.  It should
be about 1 paragraph long.
Include the major entities in the application graph data model.

```linenums="0"
For this application, list top personas that would use this application. 
Focus only on personas that would use a chatbot to ask
questions about the data within the application.
Do not list any personas that deal with application performance or security.
```

## Generate List of Questions for Each Persona

```
For the [FILE_IN_PERSONA_NAME] persona, generate a list of most frequent questions
that this persona might ask through a chatbot interface.
Including specific
parameters they might need to specify to get relevant information and
enclose the parameters in square brackets: "[" and "]".
```



