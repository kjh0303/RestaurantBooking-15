from datetime import datetime
from unittest import mock

import pytest
from pytest_mock import MockerFixture

from schedule import Customer, Schedule
from communication import SmsSender, MailSender
from booking_scheduler import BookingScheduler

@pytest.fixture
def book_scheduler():
    return BookingScheduler(10)

@pytest.fixture
def customer_wo_email(mocker: MockerFixture):
    customer = mocker.Mock(spec = Customer)
    customer.get_email.return_value = None
    customer.phone_number = "119"
    return customer

@pytest.fixture
def customer_w_email(mocker: MockerFixture):
    customer = mocker.Mock(spec = Customer)
    customer.get_email.return_value = "a@b.c"
    customer.phone_number = "119"
    return customer

def test_예약은_정시에만_가능하다_정시가_아닌경우_예약불가(book_scheduler: BookingScheduler, customer_w_email: Customer):
    sc = Schedule(datetime(2026, 7, 2, 12, 30, 0), 2, customer_w_email)

    with pytest.raises(ValueError):
        book_scheduler.add_schedule(sc)

def test_예약은_정시에만_가능하다_정시인_경우_예약가능(book_scheduler: BookingScheduler, customer_w_email: Customer):
    sc = Schedule(datetime(2026, 7, 2, 12, 0, 0), 2, customer_w_email)

    book_scheduler.add_schedule(sc)
    assert True

def test_시간대별_인원제한이_있다_같은_시간대에_Capacity_초과할_경우_예외발생(book_scheduler: BookingScheduler, customer_w_email: Customer):
    sc = Schedule(datetime(2026, 7, 2, 12, 0, 0), 20, Customer)
    with pytest.raises(ValueError):
        book_scheduler.add_schedule(sc)

def test_시간대별_인원제한이_있다_같은_시간대가_다르면_Capacity_차있어도_스케쥴_추가_성공(book_scheduler: BookingScheduler, customer_w_email: Customer):
    sc1 = Schedule(datetime(2026, 7, 2, 12, 0, 0), 10, customer_w_email)

    sc2 = Schedule(datetime(2026, 7, 2, 13, 0, 0), 10, customer_w_email)

    book_scheduler.add_schedule(sc1)
    book_scheduler.add_schedule(sc2)
    assert True

def test_예약완료시_SMS는_무조건_발송(mocker: MockerFixture, book_scheduler: BookingScheduler, customer_w_email: Customer):
    mk_sms_sender = mocker.Mock(spec = SmsSender)
    book_scheduler.set_sms_sender(mk_sms_sender)
    sc1 = Schedule(datetime(2026, 7, 2, 12, 0, 0), 10, customer_w_email)

    mk_customer2 = mocker.Mock(spec = Customer)
    mk_customer2.phone_number = "112"
    sc2 = Schedule(datetime(2026, 7, 2, 13, 0, 0), 10, customer_w_email)

    book_scheduler.add_schedule(sc1)
    book_scheduler.add_schedule(sc2)
    assert mk_sms_sender.send.call_count == 2

def test_이메일이_없는_경우에는_이메일_미발송(mocker: MockerFixture, book_scheduler: BookingScheduler, customer_wo_email: Customer):
    mk_email_sender = mocker.Mock(spec = MailSender)
    book_scheduler.set_mail_sender(mk_email_sender)
    sc = Schedule(datetime(2026, 7, 2, 12, 0, 0), 2, customer_wo_email)

    book_scheduler.add_schedule(sc)
    assert mk_email_sender.send_mail.call_count == 0

def test_이메일이_있는_경우에는_이메일_발송(mocker: MockerFixture, book_scheduler: BookingScheduler, customer_w_email: Customer):
    mk_email_sender = mocker.Mock(spec = MailSender)
    book_scheduler.set_mail_sender(mk_email_sender)

    sc1 = Schedule(datetime(2026, 7, 2, 12, 0, 0), 2, customer_w_email)

    sc2 = Schedule(datetime(2026, 7, 2, 12, 0, 0), 2, customer_w_email)

    book_scheduler.add_schedule(sc1)
    book_scheduler.add_schedule(sc2)
    assert mk_email_sender.send_mail.call_count == 2

def test_현재날짜가_일요일인_경우_예약불가_예외처리(mocker: MockerFixture, book_scheduler: BookingScheduler, customer_w_email: Customer):
    book_scheduler.check_today_is_sunday = mocker.Mock()
    book_scheduler.check_today_is_sunday.return_value = True
    mk_email_sender = mocker.Mock(spec=MailSender)
    book_scheduler.set_mail_sender(mk_email_sender)

    sc = Schedule(datetime(2026, 7, 2, 12, 0, 0), 2, customer_w_email)

    with pytest.raises(ValueError):
        book_scheduler.add_schedule(sc)

def test_현재날짜가_일요일이_아닌경우_예약가능(mocker: MockerFixture, book_scheduler: BookingScheduler, customer_w_email: Customer):
    book_scheduler.check_today_is_sunday = mocker.Mock()
    book_scheduler.check_today_is_sunday.return_value = False
    mk_email_sender = mocker.Mock(spec=MailSender)
    book_scheduler.set_mail_sender(mk_email_sender)

    sc = Schedule(datetime(2026, 7, 2, 12, 0, 0), 2, customer_w_email)

    book_scheduler.add_schedule(sc)
    assert True