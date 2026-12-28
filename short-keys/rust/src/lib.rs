use rapidhash::v3::{rapidhash_v3, rapidhash_v3_seeded, RapidSecrets};
#[no_mangle] pub unsafe extern "C" fn h_rust(p: *const u8, n: usize) -> u64 { rapidhash_v3(core::slice::from_raw_parts(p, n)) }
#[no_mangle] pub unsafe extern "C" fn s_rust(p: *const u8, n: usize, s: u64) -> u64 { rapidhash_v3_seeded(core::slice::from_raw_parts(p, n), &RapidSecrets::seed_cpp(s)) }
