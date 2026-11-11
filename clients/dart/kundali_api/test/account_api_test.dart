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


/// tests for AccountApi
void main() {
  // final instance = AccountApi();

  group('tests for AccountApi', () {
    // Accept Privacy Notice
    //
    // Record that the user accepted this privacy-notice version (sign-up, and again when the notice changes). Audit-logged.
    //
    //Future<MeResponse> acceptPrivacyNotice(PrivacyAcceptIn privacyAcceptIn, { String acceptLanguage }) async
    test('test acceptPrivacyNotice', () async {
      // TODO
    });

    // Delete My Account
    //
    // Delete your account and all your data now (hard delete). You are removed from all later training runs; encrypted backups expire by ``backups_purged_by``. If ``firebase_user_deleted`` is false, the app also deletes the Firebase account (``user.delete()``).
    //
    //Future<DeletionResponse> deleteMyAccount({ String acceptLanguage }) async
    test('test deleteMyAccount', () async {
      // TODO
    });

    // Export My Data
    //
    // Everything stored about you as one JSON document: account, profiles (decrypted), events, predictions, check-ins, questions, reactions, devices (no tokens), consent and its history.
    //
    //Future<DataExportResponse> exportMyData({ String acceptLanguage }) async
    test('test exportMyData', () async {
      // TODO
    });

    // Get Consent
    //
    // Your training-consent decision (404 until you have made one).
    //
    //Future<ConsentResponse> getConsent({ String acceptLanguage }) async
    test('test getConsent', () async {
      // TODO
    });

    // Get Me
    //
    // The signed-in account: internal id, role (from the Firebase ``role`` claim), consent and privacy-notice state. Creates the account on the first call.
    //
    //Future<MeResponse> getMe({ String acceptLanguage }) async
    test('test getMe', () async {
      // TODO
    });

    // Get Notices
    //
    // Current privacy notice and training-consent notice (versioned, in the request language), the grievance contact and the deletion period. Public: show it before sign-up.
    //
    //Future<NoticesResponse> getNotices({ String acceptLanguage }) async
    test('test getNotices', () async {
      // TODO
    });

    // Update Consent
    //
    // Grant or withdraw consent to use your data (without your name, place rounded to the district) to improve predictions. Separate from using the app; audit-logged. Withdrawal excludes you from the next and every later training run.
    //
    //Future<ConsentResponse> updateConsent(ConsentIn consentIn, { String acceptLanguage }) async
    test('test updateConsent', () async {
      // TODO
    });

  });
}
