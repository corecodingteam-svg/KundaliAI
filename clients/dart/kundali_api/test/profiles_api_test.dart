//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

import 'package:kundali_api/api.dart';
import 'package:test/test.dart';


/// tests for ProfilesApi
void main() {
  // final instance = ProfilesApi();

  group('tests for ProfilesApi', () {
    // Create Profile
    //
    // Create a birth profile: yourself (``relation: self``, at most one) or a family member (max 20 profiles). Name and birth details are encrypted at rest. 409 ``profile_limit`` / ``self_profile_exists``.
    //
    //Future<ProfileResponse> createProfile(ProfileIn profileIn, { String acceptLanguage }) async
    test('test createProfile', () async {
      // TODO
    });

    // Delete Profile
    //
    // Delete a profile and everything derived from it (events, questions, predictions, check-ins, cached charts and horoscopes).
    //
    //Future deleteProfile(String profileId, { String acceptLanguage }) async
    test('test deleteProfile', () async {
      // TODO
    });

    // Get Profile
    //
    // One profile (ETag: revalidate with If-None-Match).
    //
    //Future<ProfileResponse> getProfile(String profileId, { String acceptLanguage }) async
    test('test getProfile', () async {
      // TODO
    });

    // List Profiles
    //
    // Your profiles, oldest first.
    //
    //Future<ProfilePageResponse> listProfiles({ String cursor, int limit, String acceptLanguage }) async
    test('test listProfiles', () async {
      // TODO
    });

    // Update Profile
    //
    // Replace a profile. Its cached charts and horoscopes are dropped.
    //
    //Future<ProfileResponse> updateProfile(String profileId, ProfileIn profileIn, { String acceptLanguage }) async
    test('test updateProfile', () async {
      // TODO
    });

  });
}
