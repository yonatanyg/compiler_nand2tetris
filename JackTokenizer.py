"""
This file is part of nand2tetris, as taught in The Hebrew University, and
was written by Aviv Yaish. It is an extension to the specifications given
[here](https://www.nand2tetris.org) (Shimon Schocken and Noam Nisan, 2017),
as allowed by the Creative Common Attribution-NonCommercial-ShareAlike 3.0
Unported [License](https://creativecommons.org/licenses/by-nc-sa/3.0/).
"""
import typing

class JackTokenizer:
    """Removes all comments from the input stream and breaks it
    into Jack language tokens, as specified by the Jack grammar.
    
    # Jack Language Grammar

    A Jack file is a stream of characters. If the file represents a
    valid program, it can be tokenized into a stream of valid tokens. The
    tokens may be separated by an arbitrary number of whitespace characters, 
    and comments, which are ignored. There are three possible comment formats: 
    /* comment until closing */ , /** API comment until closing */ , and 
    // comment until the lines end.

    - xxx: quotes are used for tokens that appear verbatim (terminal).
    - xxx: regular typeface is used for names of language constructs 
           (non-terminals).
    - (): parentheses are used for grouping of language constructs.
    - x | y: indicates that either x or y can appear.
    - x?: indicates that x appears 0 or 1 times.
    - x*: indicates that x appears 0 or more times.

    ## Lexical Elements

    The Jack language includes five types of terminal elements (tokens).

    - keyword: 'class' | 'constructor' | 'function' | 'method' | 'field' | 
               'static' | 'var' | 'int' | 'char' | 'boolean' | 'void' | 'true' |
               'false' | 'null' | 'this' | 'let' | 'do' | 'if' | 'else' | 
               'while' | 'return'
    - symbol: '{' | '}' | '(' | ')' | '[' | ']' | '.' | ',' | ';' | '+' | 
              '-' | '*' | '/' | '&' | '|' | '<' | '>' | '=' | '~' | '^' | '#'
    - integerConstant: A decimal number in the range 0-32767.
    - StringConstant: '"' A sequence of Unicode characters not including 
                      double quote or newline '"'
    - identifier: A sequence of letters, digits, and underscore ('_') not 
                  starting with a digit. You can assume keywords cannot be
                  identifiers, so 'self' cannot be an identifier, etc'.

    ## Program Structure

    A Jack program is a collection of classes, each appearing in a separate 
    file. A compilation unit is a single class. A class is a sequence of tokens 
    structured according to the following context free syntax:
    
    - class: 'class' className '{' classVarDec* subroutineDec* '}'
    - classVarDec: ('static' | 'field') type varName (',' varName)* ';'
    - type: 'int' | 'char' | 'boolean' | className
    - subroutineDec: ('constructor' | 'function' | 'method') ('void' | type) 
    - subroutineName '(' parameterList ')' subroutineBody
    - parameterList: ((type varName) (',' type varName)*)?
    - subroutineBody: '{' varDec* statements '}'
    - varDec: 'var' type varName (',' varName)* ';'
    - className: identifier
    - subroutineName: identifier
    - varName: identifier

    ## Statements

    - statements: statement*
    - statement: letStatement | ifStatement | whileStatement | doStatement | 
                 returnStatement
    - letStatement: 'let' varName ('[' expression ']')? '=' expression ';'
    - ifStatement: 'if' '(' expression ')' '{' statements '}' ('else' '{' 
                   statements '}')?
    - whileStatement: 'while' '(' 'expression' ')' '{' statements '}'
    - doStatement: 'do' subroutineCall ';'
    - returnStatement: 'return' expression? ';'

    ## Expressions
    
    - expression: term (op term)*
    - term: integerConstant | stringConstant | keywordConstant | varName | 
            varName '['expression']' | subroutineCall | '(' expression ')' | 
            unaryOp term
    - subroutineCall: subroutineName '(' expressionList ')' | (className | 
                      varName) '.' subroutineName '(' expressionList ')'
    - expressionList: (expression (',' expression)* )?
    - op: '+' | '-' | '*' | '/' | '&' | '|' | '<' | '>' | '='
    - unaryOp: '-' | '~' | '^' | '#'
    - keywordConstant: 'true' | 'false' | 'null' | 'this'
    
    Note that ^, # correspond to shiftleft and shiftright, respectively.
    """
    
    keyword_set = {"class","constructor","function","method","field"
                    ,"static","var","int","char","boolean","void",
                    "true","false","null","this","let","do","if","else"
                    ,"while","return"}
    symbol_set = {'{' , '}' , '(' , ')' , '[' , ']' , '.' , ',' , ';' , '+' , 
                '-' , '*' , '/' , '&' , '|' , '<' , '>' , '=' , '~' , '^' , '#'}

    def __init__(self, input_stream: typing.TextIO) -> None:
        """Opens the input stream and gets ready to tokenize it.

        Args:
            input_stream (typing.TextIO): input stream.
        """
        # Your code goes here!
        # A good place to start is to read all the lines of the input:
        # input_lines = input_stream.read().splitlines()
        input_lines = input_stream.read().splitlines()
        self.input_lines = self.remove_comments(input_lines)
       # for line in self.input_lines:
       #     print(line)
        self.index = -1
       # print("########################")
        success,self.token_list = self.create_token_list(self.input_lines)
       # for token in self.token_list:
       #     print(token)


    def has_more_tokens(self) -> bool:
        """Do we have more tokens in the input?

        Returns:
            bool: True if there are more tokens, False otherwise.
        """
        # Your code goes here!
        return self.index + 1 < len(self.token_list)

    def advance(self) -> None:
        """Gets the next token from the input and makes it the current token. 
        This method should be called if has_more_tokens() is true. 
        Initially there is no current token.
        """
        # Your code goes here!
        self.index += 1

    def token_type(self) -> str:
        """
        Returns:
            str: the type of the current token, can be
            "KEYWORD", "SYMBOL", "IDENTIFIER", "INT_CONST", "STRING_CONST"
        """
        # Your code goes here!
        return self.token_list[self.index][1]

    def keyword(self) -> str:
        """
        Returns:
            str: the keyword which is the current token.
            Should be called only when token_type() is "KEYWORD".
            Can return "CLASS", "METHOD", "FUNCTION", "CONSTRUCTOR", "INT", 
            "BOOLEAN", "CHAR", "VOID", "VAR", "STATIC", "FIELD", "LET", "DO", 
            "IF", "ELSE", "WHILE", "RETURN", "TRUE", "FALSE", "NULL", "THIS"
        """
        # Your code goes here!
        return self.token_list[self.index][0].upper()

    def symbol(self) -> str:
        """
        Returns:
            str: the character which is the current token.
            Should be called only when token_type() is "SYMBOL".
            Recall that symbol was defined in the grammar like so:
            symbol: '{' | '}' | '(' | ')' | '[' | ']' | '.' | ',' | ';' | '+' | 
              '-' | '*' | '/' | '&' | '|' | '<' | '>' | '=' | '~' | '^' | '#'
        """
        # Your code goes here!
        return self.token_list[self.index][0]

    def identifier(self) -> str:
        """
        Returns:
            str: the identifier which is the current token.
            Should be called only when token_type() is "IDENTIFIER".
            Recall that identifiers were defined in the grammar like so:
            identifier: A sequence of letters, digits, and underscore ('_') not 
                  starting with a digit. You can assume keywords cannot be
                  identifiers, so 'self' cannot be an identifier, etc'.
        """
        # Your code goes here!
        return self.token_list[self.index][0]

    def int_val(self) -> int:
        """
        Returns:
            str: the integer value of the current token.
            Should be called only when token_type() is "INT_CONST".
            Recall that integerConstant was defined in the grammar like so:
            integerConstant: A decimal number in the range 0-32767.
        """
        # Your code goes here!
        return int(self.token_list[self.index][0])

    def string_val(self) -> str:
        """
        Returns:
            str: the string value of the current token, without the double 
            quotes. Should be called only when token_type() is "STRING_CONST".
            Recall that StringConstant was defined in the grammar like so:
            StringConstant: '"' A sequence of Unicode characters not including 
                      double quote or newline '"'
        """
        # Your code goes here!
        return self.token_list[self.index][0][1:-1]


    def remove_comments(self,code_list):
        cleaned_code = []
        in_comment_block = False
        in_doc_comment_block = False
        
        for code in code_list: 
            new_code = []
            char_index = 0
            in_quotes = False
            while char_index < len(code):
                c = code[char_index]
                if not in_comment_block and not in_doc_comment_block:
                    if c == '"':
                        in_quotes = not in_quotes
                    if not in_quotes:
                        if char_index + 2 <= len(code) and code[char_index:char_index + 2] == "//":
                            # Single-line comment, ignore until end of line
                            break
                        elif char_index + 2 <= len(code) and code[char_index:char_index + 2] == "/*":
                            # Start of multi-line comment block
                            in_comment_block = True
                            continue
                        elif char_index + 3 <= len(code) and code[char_index:char_index + 3] == "/**":
                            # Start of JavaDoc-style multi-line comment block
                            in_doc_comment_block = True
                            continue
               
                elif char_index + 2 <= len(code) and code[char_index:char_index + 2] == "*/":
                    # End of multi-line comment block
                    in_comment_block = False
                    in_doc_comment_block = False
                    char_index += 2 
                    continue

                if not in_comment_block and not in_doc_comment_block:
                    new_code.append(c)
                char_index += 1
            
            if len(new_code) > 0:
                cleaned_code.append(("".join(new_code)).strip())

        return cleaned_code
    
    #keyword_set = {'class', 'constructor', 'function', 'method', 'field', 'static', 'var', 'int', 'char', 'boolean', 'void', 'true', 'false', 'null', 'this', 'let', 'do', 'if', 'else', 'while', 'return'}
    #symbol_set = {'{', '}', '(', ')', '[', ']', '.', ',', ';', '+', '-', '*', '/', '&', '|', '<', '>', '=', '~', '^', '#'}
    def is_token(self,s):
        if s in self.keyword_set:
            return True, "KEYWORD"
        elif s in self.symbol_set:
            return True, "SYMBOL"
        elif s.isdigit() and 0 <= int(s) <= 32767:
            return True, "INT_CONST"
        elif s.startswith('"') and s.endswith('"'):
            return True, "STRING_CONST"
        elif s.isidentifier() and not s in self.keyword_set:
            return True, "IDENTIFIER"
        else:
            return False, ""

    def create_token_list(self,code_lines):
        token_list = []
        for line in code_lines:
            token = ""
            in_quotes = False

            for c in line:
                token += c

                if c == '"':
                    in_quotes = not in_quotes

                is_tok, tok_type = self.is_token(token.strip())
                if not in_quotes:
                    if c == ' ':
                        if token.strip() != "":
                            if is_tok:
                                token_list.append((token.strip(), tok_type))
                                token = ""
                            else:
                                return False,[]
                            
                    elif c in self.symbol_set:
                        tok_without_last = token[:-1]
                        if (tok_without_last.strip() != ""):
                            is_tok_without, tok_type_without = self.is_token(tok_without_last.strip())
                            if is_tok_without:
                                token_list.append((tok_without_last.strip(), tok_type_without))
                        token = c
                        is_tok, tok_type = self.is_token(token.strip())
                        token_list.append((token.strip(), tok_type))
                        token = ""
                    elif c.isdigit():
                        if token.strip() != "":
                            if not is_tok:
                                return False,[]
                        
                    elif not c.isalnum() and c != '_':
                        if is_tok:
                            token_list.append((token.strip(), tok_type))
                        token = ""

            if token.strip() != "":
                is_tok, tok_type = self.is_token(token.strip())
                if is_tok:
                    token_list.append((token.strip(), tok_type))

        return True, token_list



