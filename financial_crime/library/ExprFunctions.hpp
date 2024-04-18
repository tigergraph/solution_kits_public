#ifndef EXPRFUNCTIONS_HPP_
#define EXPRFUNCTIONS_HPP_

#include <stdlib.h>
#include <stdio.h>
#include <string>
#include <gle/engine/cpplib/headers.hpp>
#include <chrono>
#include <iostream>
#include <cmath>
#include <cassert>
#include <sstream>
#include <iomanip>
#include <cstdlib>
#include <chrono>
#include <algorithm>
#include <array>
#include "ExprUtil.hpp"

namespace UDIMPL
{
  typedef std::string string; // XXX DON'T REMOVE
  
  inline bool string_not_empty (string str) {
    if (str.empty()) {
      return false;
    } else {
     return true;
    }
  }
  
  inline double str_to_double (string str) {
    return std::stod (str);
  }
  
  inline bool string_to_bool (string str) {
    if (str == "TRUE") {
      return true;
    } else {
     return false;
    }
  }
}
#endif
