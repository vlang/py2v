module main

import strconv
import math.bits as py2v_math_bits1

pub struct Labeler {
pub mut:
	left  string
	right string
}

fn (mut self Labeler) init(left string, right string) {
	self.left = left
	self.right = right
}

fn (self Labeler) pick_title(flag bool) string {
	return py2v_ascii_title1((if flag { self.left } else { self.right }))
}

fn (self Labeler) deep_title(n int) string {
	return py2v_ascii_title1((if n == 0 {
		self.left
	} else {
		if n == 1 {
			self.left
		} else {
			if n == 2 {
				self.left
			} else {
				if n == 3 {
					self.left
				} else {
					if n == 4 {
						self.left
					} else {
						if n == 5 {
							self.left
						} else {
							if n == 6 {
								self.left
							} else {
								if n == 7 {
									self.left
								} else {
									if n == 8 {
										self.left
									} else {
										if n == 9 {
											self.left
										} else {
											if n == 10 {
												self.left
											} else {
												if n == 11 {
													self.left
												} else {
													if n == 12 {
														self.left
													} else {
														if n == 13 {
															self.left
														} else {
															if n == 14 {
																self.left
															} else {
																if n == 15 {
																	self.left
																} else {
																	if n == 16 {
																		self.left
																	} else {
																		if n == 17 {
																			self.left
																		} else {
																			if n == 18 {
																				self.left
																			} else {
																				if n == 19 {
																					self.left
																				} else {
																					if n == 20 {
																						self.left
																					} else {
																						if n == 21 {
																							self.left
																						} else {
																							if n == 22 {
																								self.left
																							} else {
																								if n == 23 {
																									self.left
																								} else {
																									self.right
																								}
																							}
																						}
																					}
																				}
																			}
																		}
																	}
																}
															}
														}
													}
												}
											}
										}
									}
								}
							}
						}
					}
				}
			}
		}
	}))
}

pub fn py2v_new_labeler(left string, right string) Labeler {
	mut py2v_instance := Labeler{}
	py2v_instance.init(left, right)
	return py2v_instance
}

fn maybe_label(flag bool) ?string {
	return if flag { 'present' } else { none }
}

fn deep_chain(n int) string {
	return (if n == 0 {
		'c0'
	} else {
		if n == 1 {
			'c1'
		} else {
			if n == 2 {
				'c2'
			} else {
				if n == 3 {
					'c3'
				} else {
					if n == 4 {
						'c4'
					} else {
						if n == 5 {
							'c5'
						} else {
							if n == 6 {
								'c6'
							} else {
								if n == 7 {
									'c7'
								} else {
									if n == 8 {
										'c8'
									} else {
										if n == 9 {
											'c9'
										} else {
											if n == 10 {
												'c10'
											} else {
												if n == 11 {
													'c11'
												} else {
													if n == 12 {
														'c12'
													} else {
														if n == 13 {
															'c13'
														} else {
															if n == 14 {
																'c14'
															} else {
																if n == 15 {
																	'c15'
																} else {
																	if n == 16 {
																		'c16'
																	} else {
																		if n == 17 {
																			'c17'
																		} else {
																			if n == 18 {
																				'c18'
																			} else {
																				if n == 19 {
																					'c19'
																				} else {
																					if n == 20 {
																						'c20'
																					} else {
																						if n == 21 {
																							'c21'
																						} else {
																							if n == 22 {
																								'c22'
																							} else {
																								if n == 23 {
																									'c23'
																								} else {
																									'last'
																								}
																							}
																						}
																					}
																				}
																			}
																		}
																	}
																}
															}
														}
													}
												}
											}
										}
									}
								}
							}
						}
					}
				}
			}
		}
	}).to_upper()
}

fn demo(flag bool, alt bool) {
	println(if flag { 'Hello World' } else { 'Good Day' })
	println((if py2v_ascii_islower1((if flag { 'abc' } else { 'ABC' })) { 'True' } else { 'False' }).str() + ' ' + (if py2v_ascii_isupper1((if flag {
		'abc'
	} else {
		'ABC'
	})) {
		'True'
	} else {
		'False'
	}).str())
	println(py2v_string_center1((if flag { 'hi' } else { 'yo' }), 5, '.', -1))
	println((if flag {
		'x'
	} else {
		if alt { 'y' } else { 'z' }
	}).to_upper())
	println((py2v_hex1(if flag { true } else { false })).str() + ' ' + (py2v_oct1(if flag {
		true
	} else {
		false
	})).str())
	println([(py2v_bit_length1(if flag { 3 } else { 15 })).str(),
		(py2v_bit_count1(if flag { 3 } else { 15 })).str()].join(' '))
	println(py2v_float_text1(f64(if flag { 1 } else { 3 }) / 2))
	println(if flag { Py2vNumber(int(1)) } else { Py2vNumber(f64(2.5)) })
	println(py2v_optional_text1(maybe_label(flag)))
	lbl := py2v_new_labeler('alpha beta', 'gamma delta')
	println(lbl.pick_title(flag))
}

fn main_func() {
	demo(true, false)
	demo(false, true)
	demo(false, false)
	println('${deep_chain(-1)} ${deep_chain(23)}')
	println(py2v_new_labeler('alpha beta', 'gamma delta').deep_title(-1))
}

fn py2v_ascii_title1(value string) string {
	mut bytes := value.bytes()
	mut in_cased := false
	for i, b in bytes {
		if b >= 128 { panic('py2v: title of non-ASCII text is unsupported') }
		if b.is_letter() {
			if !in_cased {
				if b >= `a` && b <= `z` { bytes[i] = b - 32 }
			} else if b >= `A` && b <= `Z` {
				bytes[i] = b + 32
			}
			in_cased = true
		} else {
			in_cased = false
		}
	}
	return bytes.bytestr()
}

fn py2v_ascii_islower1(value string) bool {
	mut has_cased := false
	for b in value {
		if b >= 128 { panic('py2v: islower of non-ASCII text is unsupported') }
		if b >= `A` && b <= `Z` { return false }
		if b >= `a` && b <= `z` { has_cased = true }
	}
	return has_cased
}

fn py2v_ascii_isupper1(value string) bool {
	mut has_cased := false
	for b in value {
		if b >= 128 { panic('py2v: isupper of non-ASCII text is unsupported') }
		if b >= `a` && b <= `z` { return false }
		if b >= `A` && b <= `Z` { has_cased = true }
	}
	return has_cased
}

fn py2v_string_center1(value string, width int, fill string, side int) string {
	if fill.runes().len != 1 {
		panic('TypeError: The fill character must be exactly one character long')
	}
	length := value.runes().len
	if width <= length {
		return value
	}
	padding := width - length
	left := match side {
		-1 { 0 }
		1 { padding }
		else { padding / 2 + (padding & width & 1) }
	}
	return fill.repeat(left) + value + fill.repeat(padding - left)
}

fn py2v_hex1[T](value T) string {
	$if T is bool {
		return if value { '0x1' } else { '0x0' }
	} $else $if T is int || T is i64 || T is i8 || T is i16 || T is i32 {
		n := i64(value)
		if n < 0 {
			return '-0x' + strconv.format_uint(u64(0) - u64(n), 16)
		}
		return '0x' + strconv.format_uint(u64(n), 16)
	} $else $if T is u64 || T is u8 || T is u16 || T is u32 {
		return '0x' + strconv.format_uint(u64(value), 16)
	} $else {
		$compile_error('py2v_unsupported_hex: native integer required')
	}
}

fn py2v_oct1[T](value T) string {
	$if T is bool {
		return if value { '0o1' } else { '0o0' }
	} $else $if T is int || T is i64 || T is i8 || T is i16 || T is i32 {
		n := i64(value)
		if n < 0 {
			return '-0o' + strconv.format_uint(u64(0) - u64(n), 8)
		}
		return '0o' + strconv.format_uint(u64(n), 8)
	} $else $if T is u8 || T is u16 || T is u32 {
		return '0o' + strconv.format_uint(u64(value), 8)
	} $else {
		$compile_error('py2v_unsupported_oct: native integer required')
	}
}

fn py2v_bit_length1[T](value T) int {
	$if T is bool {
		return if value { 1 } else { 0 }
	} $else $if T is int || T is i64 {
		x := i64(value)
		magnitude := if x < 0 { u64(-(x + 1)) + 1 } else { u64(x) }
		return py2v_math_bits1.len_64(magnitude)
	} $else {
		$compile_error('py2v_unsupported_bit_length: native signed integer required')
	}
}

fn py2v_bit_count1[T](value T) int {
	$if T is bool {
		return if value { 1 } else { 0 }
	} $else $if T is int || T is i64 {
		x := i64(value)
		magnitude := if x < 0 { u64(-(x + 1)) + 1 } else { u64(x) }
		return py2v_math_bits1.ones_count_64(magnitude)
	} $else {
		$compile_error('py2v_unsupported_bit_count: native signed integer required')
	}
}

fn py2v_float_text1[T](value T) string {
	$if T is $float {
		scientific := strconv.f64_to_str(f64(value), 16)
		marker := scientific.index('e') or { return scientific.trim_left('+') }
		exponent := scientific[marker + 1..].int()
		if exponent < -4 || exponent >= 16 {
			return scientific
		}
		sign := if scientific.starts_with('-') { '-' } else { '' }
		digits := scientific[sign.len..marker].replace('.', '')
		point := exponent + 1
		if point <= 0 {
			return sign + '0.' + '0'.repeat(-point) + digits
		}
		if point >= digits.len {
			return sign + digits + '0'.repeat(point - digits.len) + '.0'
		}
		return sign + digits[..point] + '.' + digits[point..]
	} $else {
		return value.str()
	}
}

type Py2vNumber = f64 | int

fn (value Py2vNumber) str() string {
	return match value {
		f64 { py2v_float_text1(value) }
		int { value.str() }
	}
}

fn py2v_optional_text1[T](value T) string {
	$if T is $option {
		return if v := value { py2v_optional_text1(v) } else { 'None' }
	} $else $if T is $pointer {
		return py2v_optional_text1(*value)
	} $else $if T is $array {
		mut items := []string{cap: value.len}
		for item in value {
			items << py2v_optional_repr1(item)
		}
		return '[' + items.join(', ') + ']'
	} $else $if T is $map {
		mut items := []string{cap: value.len}
		for key, item in value {
			items << py2v_optional_repr1(key) + ': ' + py2v_optional_repr1(item)
		}
		return '{' + items.join(', ') + '}'
	} $else $if T is bool {
		return if value { 'True' } else { 'False' }
	} $else $if T is $float {
		return py2v_float_text1(value)
	} $else $if T is string {
		return value
	} $else {
		$for method in T.methods {
			$if method.name == 'str' {
				return value.str()
			}
		}
		$for method in T.methods {
			$if method.name == 'py2v_dunder_repr' {
				return value.py2v_dunder_repr()
			}
		}
		$if T is $struct {
			flush_stdout()
			eprintln('py2v unsupported: default Python object representation requires runtime identity')
			exit(1)
		}
		return value.str()
	}
}

fn main() {
	main_func()
}
