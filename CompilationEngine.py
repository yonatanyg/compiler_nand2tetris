"""
This file is part of nand2tetris, as taught in The Hebrew University, and
was written by Aviv Yaish. It is an extension to the specifications given
[here](https://www.nand2tetris.org) (Shimon Schocken and Noam Nisan, 2017),
as allowed by the Creative Common Attribution-NonCommercial-ShareAlike 3.0
Unported [License](https://creativecommons.org/licenses/by-nc-sa/3.0/).
"""
import typing
from SymbolTable import SymbolTable
from VMWriter import VMWriter

class CompilationEngine:
    """Gets input from a JackTokenizer and emits its parsed structure into an
    output stream.
    """
    kind_to_segment = {
    'ARG': 'ARG',
    'STATIC': 'STATIC',
    'VAR': 'LOCAL',
    'FIELD': 'THIS'
    }

    op_to_arithmetic =  {
    '+': 'ADD',
    '-': 'SUB',
    '=': 'EQ',
    '>': 'GT',
    '<': 'LT',
    '&': 'AND',
    '|': 'OR'
  }

    unaryOp_to_arithmetic = {
        '-': 'NEG',
        '~': 'NOT',
        '^': 'SHIFTLEFT',
        '#': 'SHIFTRIGHT'
    }

    op_set = {'+','-','*','/','&','|','<','>','='}
    unaryOp_set = { '-' , '~' , '^' , '#'}

    #def __init__(self, input_stream: "JackTokenizer", output_stream) -> None:
    def __init__(self, input_stream, output_stream) -> None:
        """
        Creates a new compilation engine with the given input and output. The
        next routine called must be compileClass()
        :param input_stream: The input stream.
        :param output_stream: The output stream.
        """

        self.tokenizer = input_stream
        self.vm_writer = VMWriter(output_stream)
        self.class_name = ""
        self.symbol_table = SymbolTable()
        self.if_counter = 0
        self.while_counter = 0

    def compile_class(self) -> None:
        """Compiles a complete class."""
        # - class: 'class' className '{' classVarDec* subroutineDec* '}'
        if (self.tokenizer.has_more_tokens()):
                
            self.tokenizer.advance()
            #class
            self.tokenizer.advance()
            #className
            self.class_name = self.tokenizer.identifier() 
            self.tokenizer.advance()
            #{
            self.tokenizer.advance()
            #classVarDec*
            while (self.tokenizer.keyword() in ["STATIC","FIELD"]):
                self.compile_class_var_dec()
                self.tokenizer.advance()

            #subroutineDec*
            while (self.tokenizer.keyword() in ["CONSTRUCTOR","FUNCTION","METHOD"]):
                self.compile_subroutine()
            #}

            

    def compile_class_var_dec(self) -> None:
        """Compiles a static declaration or a field declaration."""
        #- classVarDec: ('static' | 'field') type varName (',' varName)* ';'

        #('static' | 'field')
        kind = self.tokenizer.keyword()
        self.tokenizer.advance()

        #type
        cur_type = self.get_type()
        self.tokenizer.advance()

        #varName
        name_list = [self.tokenizer.identifier()]
        self.tokenizer.advance()
        
        #(',' varName)*
        while self.tokenizer.symbol() == ",":
            #,
            self.tokenizer.advance()
            #varName
            name_list += [self.tokenizer.identifier()]
            self.tokenizer.advance()
        #;
        for name in name_list:
            self.symbol_table.define(name,cur_type,kind)

    def compile_subroutine(self) -> None:
        """
        Compiles a complete method, function, or constructor.
        You can assume that classes with constructors have at least one field,
        you will understand why this is necessary in project 11.
        """
        # Your code goes here!
       # - subroutineDec: ('constructor' | 'function' | 'method') ('void' | type) 
       # - subroutineName '(' parameterList ')' subroutineBody

        #('constructor' | 'function' | 'method')
        subroutine_type = self.tokenizer.keyword()
        self.tokenizer.advance()
        #('void' | type) 
        self.tokenizer.advance()
        #subroutineName
        subroutine_name = self.tokenizer.identifier()
        self.tokenizer.advance()

        self.symbol_table.start_subroutine()
        if subroutine_type == 'METHOD':
            self.symbol_table.define('this', self.class_name, 'ARG')

        #(
        self.tokenizer.advance()
        #parameterList
        self.compile_parameter_list()
        #)
        self.tokenizer.advance()

        #subroutineBody: '{' varDec* statements '}'
        #subroutineBody
        #{
        self.tokenizer.advance()

        #varDec*
        while (self.tokenizer.token_type() == "KEYWORD" and \
                self.tokenizer.keyword() == "VAR"):
            self.compile_var_dec()
            self.tokenizer.advance()

        function_name = '{}.{}'.format(self.class_name, subroutine_name)
        num_locals = self.symbol_table.var_count('VAR')
        self.vm_writer.write_function(function_name, num_locals)
        

        if subroutine_type == "CONSTRUCTOR":
            
            num_fields = self.symbol_table.var_count('FIELD')
            self.vm_writer.write_push('CONST', num_fields)
            self.vm_writer.write_call('Memory.alloc', 1)
            self.vm_writer.write_pop('POINTER', 0)
            
        elif subroutine_type == "METHOD":
            self.vm_writer.write_push('ARG', 0)
            self.vm_writer.write_pop('POINTER', 0)
        
        #statements
        self.compile_statements()
        #}
        self.tokenizer.advance()


    def compile_parameter_list(self) -> None:
        """Compiles a (possibly empty) parameter list, not including the 
        enclosing "()".
        """
        # - parameterList: ((type varName) (',' type varName)*)?
        #self.write_general("parameterList")
        #self.indentation+=1

        if self.tokenizer.token_type() != "SYMBOL":
            #type
            cur_type = self.get_type()
            self.tokenizer.advance()
            #varName
            cur_name = self.tokenizer.identifier()
            self.symbol_table.define(cur_name,cur_type,"ARG")
            self.tokenizer.advance()
            

            while self.tokenizer.symbol() == ",":
                #,
                self.tokenizer.advance()
                #type
                cur_type = self.get_type()
                self.tokenizer.advance()
                #varName
                cur_name = self.tokenizer.identifier()
                self.symbol_table.define(cur_name,cur_type,"ARG")
                self.tokenizer.advance()
                

        


    def compile_var_dec(self) -> None:
        """Compiles a var declaration."""
        #- varDec: 'var' type varName (',' varName)* ';'


        #'var'
        self.tokenizer.advance()
        #type
        var_type = self.get_type()
        self.tokenizer.advance()
        #varName
        names = [self.tokenizer.identifier()]
        self.tokenizer.advance()
        while self.tokenizer.symbol() == ",":
            #,
            self.tokenizer.advance()
            names += [self.tokenizer.identifier()]
            self.tokenizer.advance()
        #;
        
        for name in names:
            self.symbol_table.define(name,var_type,"VAR")
        

    def compile_subroutinebody(self):
        #subroutineBody: '{' varDec* statements '}'
        self.write_general("subroutineBody")
        self.indentation+=1

        self.write_symbol()
        self.tokenizer.advance()

        while (self.tokenizer.token_type() == "KEYWORD" and \
                self.tokenizer.keyword() == "VAR"):
            self.compile_var_dec()
            self.tokenizer.advance()
        
        self.compile_statements()

        self.write_symbol()

        self.indentation-=1
        self.write_general("/subroutineBody")



    def compile_statements(self) -> None:
        """Compiles a sequence of statements, not including the enclosing 
        "{}".
        - statements: statement*
        - statement: letStatement | ifStatement | whileStatement | doStatement | 
                 returnStatement
        - letStatement: 'let' varName ('[' expression ']')? '=' expression ';'
        - ifStatement: 'if' '(' expression ')' '{' statements '}' ('else' '{' 
                    statements '}')?
        - whileStatement: 'while' '(' 'expression' ')' '{' statements '}'
        - doStatement: 'do' subroutineCall ';'
        - returnStatement: 'return' expression? ';'
        """

        while (self.tokenizer.token_type()=="KEYWORD" and \
             self.tokenizer.keyword() in ["LET","IF","WHILE","DO","RETURN"]):     
            if self.tokenizer.keyword() == "LET":
                self.compile_let()
            elif self.tokenizer.keyword() == "IF":
                self.compile_if()
            elif self.tokenizer.keyword() == "WHILE":
                self.compile_while()
            elif self.tokenizer.keyword() == "DO":
                self.compile_do()
            elif self.tokenizer.keyword() == "RETURN":
                self.compile_return()

    
    def compile_subroutineCall(self):
        # subroutineCall: subroutineName '(' expressionList ')' | (className | 
        #              varName) '.' subroutineName '(' expressionList ')'
        #subroutineName/ className/varName
        name = self.tokenizer.identifier()
        self.tokenizer.advance()

        args_amount = 0

        if (self.tokenizer.symbol() == "."):
            #.
            self.tokenizer.advance()
            #subroutineName
            subname = self.tokenizer.identifier()
            self.tokenizer.advance()
        

            the_type = self.symbol_table.type_of(name)
            if the_type != None: #instance of class
                the_kind = self.symbol_table.kind_of(name)
                the_index = self.symbol_table.index_of(name)

                self.vm_writer.write_push(self.kind_to_segment[the_kind], the_index)

                function_name = "{}.{}".format(the_type, subname)
                args_amount += 1
            else:
                class_name = name
                function_name = "{}.{}".format(class_name, subname)
        else:
            function_name = "{}.{}".format(self.class_name, name)
            args_amount += 1

            self.vm_writer.write_push('POINTER', 0)


        #(
        self.tokenizer.advance()
        #expressionList
        args_amount += self.compile_expression_list()
        #)
        self.vm_writer.write_call(function_name,args_amount)

    def compile_do(self) -> None:
        """Compiles a do statement."""
        # doStatement: 'do' subroutineCall ';'

        #do
        self.tokenizer.advance()

        #subroutineCall
        self.compile_subroutineCall()
        self.tokenizer.advance()
        self.vm_writer.write_pop('TEMP', 0)
        #;
        self.tokenizer.advance()
        


    def compile_let(self) -> None:
        """Compiles a let statement."""
        #- letStatement: 'let' varName ('[' expression ']')? '=' expression ';'
      #  self.write_general("letStatement")
      #  self.indentation+=1

       # let
        self.tokenizer.advance()
        #varName
        varName = self.tokenizer.identifier()
        self.tokenizer.advance()
        kind = self.symbol_table.kind_of(varName)
        index = self.symbol_table.index_of(varName)
        if self.tokenizer.symbol() == "[":
            #[
            self.tokenizer.advance()
            self.compile_expression()
            #]
            self.tokenizer.advance()

            
            self.vm_writer.write_push(self.kind_to_segment[kind],index)

            self.vm_writer.write_arithmetic("ADD")

            
            #=
            self.tokenizer.advance()

            self.compile_expression()

            self.vm_writer.write_pop("TEMP",0)
            self.vm_writer.write_pop("POINTER",1)
            self.vm_writer.write_push("TEMP",0)
            self.vm_writer.write_pop("THAT",0)

        else:
            #=
            self.tokenizer.advance()
            self.compile_expression()
            self.vm_writer.write_pop(self.kind_to_segment[kind],index)

        #;
        self.tokenizer.advance()


    def compile_while(self) -> None:
        """Compiles a while statement."""
        #whileStatement: 'while' '(' expression ')' '{' statements '}'


        #'while'
        self.tokenizer.advance()
        counter = self.while_counter
        self.while_counter += 1
        #(
        self.tokenizer.advance()
        self.vm_writer.write_label("WHILE_EXP{}".format(counter))
        #expression
        self.compile_expression()
        #)
        self.vm_writer.write_arithmetic("NOT")
        self.tokenizer.advance()
        self.vm_writer.write_if("WHILE_END{}".format(counter))
        #{
        self.tokenizer.advance()
        #statements
        self.compile_statements()
        #}
        self.vm_writer.write_goto("WHILE_EXP{}".format(counter))
        self.tokenizer.advance()

        self.vm_writer.write_label("WHILE_END{}".format(counter))
        
    def compile_return(self) -> None:
        """Compiles a return statement."""
        # returnStatement: 'return' expression? ';'
        #'return'
        self.tokenizer.advance()

        if not (self.tokenizer.token_type() == "SYMBOL" and \
                    self.tokenizer.symbol() == ";"):
            self.compile_expression()
        else:
            self.vm_writer.write_push('CONST', 0)
        
        #';'
        self.tokenizer.advance()

        self.vm_writer.write_return()


    def compile_if(self) -> None:
        """Compiles a if statement, possibly with a trailing else clause."""
        # Your code goes here!
        #- ifStatement: 'if' '(' expression ')' '{' statements '}'
        #  ('else' '{'  statements '}')?

        counter = self.if_counter
        self.if_counter+=1
        #if
        self.tokenizer.advance()

        #(
        
        self.tokenizer.advance()
        #expression
        self.compile_expression()

        #)
        self.tokenizer.advance()
        
        #{
        self.tokenizer.advance()

        self.vm_writer.write_if("IF_TRUE{}".format(counter))
        self.vm_writer.write_goto("IF_FALSE{}".format(counter))
        self.vm_writer.write_label("IF_TRUE{}".format(counter))
        self.compile_statements()

        #}
        self.tokenizer.advance()

        if (self.tokenizer.token_type()=="KEYWORD" and \
             self.tokenizer.keyword() == "ELSE"):

             #  ('else' '{'  statements '}')?
             #'else'
             self.tokenizer.advance()
             
             #{
             self.tokenizer.advance()

             self.vm_writer.write_goto("IF_END{}".format(counter))


             self.vm_writer.write_label("IF_FALSE{}".format(counter))

             self.compile_statements()

             #}
             self.tokenizer.advance()

             self.vm_writer.write_label("IF_END{}".format(counter))
        else:
            self.vm_writer.write_label("IF_FALSE{}".format(counter))
        

        
        

    def compile_expression(self) -> None:
        """Compiles an expression."""
        #- expression: term (op term)*

        self.compile_term()

        while (self.tokenizer.token_type() == "SYMBOL" and \
            self.tokenizer.symbol() in self.op_set):
            #op
            op = self.tokenizer.symbol()
            self.tokenizer.advance()
            #term
            self.compile_term()

            if op in self.op_to_arithmetic.keys():
                self.vm_writer.write_arithmetic(self.op_to_arithmetic[op])
            elif op == "*":
                self.vm_writer.write_call("Math.multiply",2)
            elif op == "/":
                self.vm_writer.write_call("Math.divide", 2)


    def compile_term(self) -> None:
        """Compiles a term. 
        This routine is faced with a slight difficulty when
        trying to decide between some of the alternative parsing rules.
        Specifically, if the current token is an identifier, the routing must
        distinguish between a variable, an array entry, and a subroutine call.
        A single look-ahead token, which may be one of "[", "(", or "." suffices
        to distinguish between the three possibilities. Any other token is not
        part of this term and should not be advanced over.
        """
        """
        - term: integerConstant | stringConstant | keywordConstant | varName | 
                varName '['expression']' | subroutineCall | '(' expression ')' | 
                unaryOp term
        """
        
        # Your code goes here!
        if (self.tokenizer.token_type()=="IDENTIFIER"):
            self._handle_term_identifier()
            return
        elif (self.tokenizer.token_type()=="INT_CONST"): 
            #self.write_intconst()
            self.vm_writer.write_push("CONST", self.tokenizer.int_val())
        elif (self.tokenizer.token_type()=="STRING_CONST"): 
            #self.write_strconst()
            self.compile_string()
        elif (self.tokenizer.token_type()=="KEYWORD"): 
            #- keywordConstant: 'true' | 'false' | 'null' | 'this'
            self.compile_keyword()
        elif (self.tokenizer.token_type()=="SYMBOL"):
            if self.tokenizer.symbol() in self.unaryOp_set:
                #unaryOp
                op = self.tokenizer.symbol()
                self.tokenizer.advance()
                #term
                self.compile_term()
                self.vm_writer.write_arithmetic(self.unaryOp_to_arithmetic[op])
            else:
                #(
                self.tokenizer.advance()
                #expression
                self.compile_expression()
                #)
                self.tokenizer.advance()
            return
        self.tokenizer.advance()
    
    def _handle_term_identifier(self):
        #self.write_identifier()
        name = self.tokenizer.identifier()
        kind = self.symbol_table.kind_of(name)
        index = self.symbol_table.index_of(name)
        self.tokenizer.advance()

        if (self.tokenizer.token_type() == "SYMBOL" and \
            self.tokenizer.symbol() in ['[','(','.']):
            if self.tokenizer.symbol() == '[':
                #varName '['expression']'
                #'['
                self.tokenizer.advance()
                #expression
                self.compile_expression()
                #']'
                self.tokenizer.advance()
                
                self.vm_writer.write_push(self.kind_to_segment[kind], index)

                self.vm_writer.write_arithmetic("ADD")
                self.vm_writer.write_pop('POINTER', 1)
                self.vm_writer.write_push('THAT', 0)
            
            elif self.tokenizer.symbol() == '(':
                
                function_name = "{}.{}".format(self.class_name, name)
                args_amount = 1

                self.vm_writer.write_push('POINTER', 0)

                #(
                self.tokenizer.advance()
                #expressionList
                args_amount += self.compile_expression_list()
                #)
                self.vm_writer.write_call(function_name,args_amount)

            elif self.tokenizer.symbol() == '.':

                #.
                self.tokenizer.advance()
                #subroutineName
                subname = self.tokenizer.identifier()
                self.tokenizer.advance()
                args_amount = 0
                the_type = self.symbol_table.type_of(name)
                if the_type != None: #instance of class
                    self.vm_writer.write_push(self.kind_to_segment[kind], index)

                    function_name = "{}.{}".format(the_type, subname)
                    args_amount += 1
                else:
                    class_name = name
                    function_name = "{}.{}".format(class_name, subname)
                #(
                self.tokenizer.advance()
                #expressionList
                args_amount += self.compile_expression_list()
                #)
                self.tokenizer.advance()
                self.vm_writer.write_call(function_name,args_amount)
        else:
            self.vm_writer.write_push(self.kind_to_segment[kind],index)      
        

    def compile_expression_list(self):
        """Compiles a (possibly empty) comma-separated list of expressions.
            API_change - return num of expressions compiled
        """
        #- expressionList: (expression (',' expression)* )?
        num = 0

        if not (self.tokenizer.token_type()== "SYMBOL" and \
                self.tokenizer.symbol() == ')'):
            self.compile_expression()
            num+=1
        while (self.tokenizer.symbol()==","):
            #,
            self.tokenizer.advance()

            self.compile_expression()
            num+=1
        
        return num

    def compile_string(self):
        s = self.tokenizer.string_val() # stringConstant

        self.vm_writer.write_push('CONST', len(s))
        self.vm_writer.write_call('String.new', 1)

        for c in s:
            self.vm_writer.write_push('CONST', ord(c))
            self.vm_writer.write_call('String.appendChar', 2)
    
    def compile_keyword(self):
        keyword = self.tokenizer.keyword()
        #keywordConstant: 'true' | 'false' | 'null' | 'this'
        if keyword == "THIS":
            self.vm_writer.write_push("POINTER", 0)
        else:
            self.vm_writer.write_push("CONST", 0)

            if keyword == "TRUE":
                self.vm_writer.write_arithmetic("NOT")
            
    def get_type(self):
        if self.tokenizer.token_type() == "KEYWORD":
            return self.tokenizer.keyword()
        else: #className
            return self.tokenizer.identifier()